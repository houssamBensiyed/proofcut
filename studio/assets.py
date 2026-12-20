"""Demand-driven image jobs and one spoken section per Google request."""

import base64
import hashlib
import io
import json
import os
import re
import struct
import sys
import urllib.error
import urllib.request
import wave
from collections import deque
from pathlib import Path

from .plan import digest, film, local, locked, read, require, save

VOICE_MODEL = "gemini-3.8-flash-tts"
NARRATOR = "Charon"
DIRECTION = (
    "Mature male British documentary narrator. Speak to one listener in a warm, "
    "natural lower register. Use clear consonants, measured pacing and a breath "
    "between ideas. Let the words carry the drama. "
)


class QuotaExhausted(ValueError):
    """All requests were declined before generation."""


class ProviderError(ValueError):
    def __init__(self, status):
        self.status = status
        super().__init__(
            f"Provider returned HTTP {status}. Check access, quota and model availability."
        )


def post(url, headers, body):
    request = urllib.request.Request(
        url,
        data=body if isinstance(body, bytes) else json.dumps(body).encode(),
        headers={"Content-Type": "application/json", **headers},
    )
    try:
        with urllib.request.urlopen(request, timeout=240) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        error.close()
        raise ProviderError(error.code) from None


def secret(key):
    require(os.environ.get(key), f"Set {key} in the environment for this opt-in operation.")
    return os.environ[key]


def gemini_keys():
    """Use the primary key first, then distinct numbered secrets in numeric order."""
    slots = {0: os.environ.get("GEMINI_API_KEY", "").strip()}
    for name in os.environ:
        match = re.fullmatch(r"GEMINI_API_KEY_([1-9][0-9]*)", name)
        if match:
            slots[int(match[1])] = os.environ[name].strip()
    return deque(dict.fromkeys(slots[i] for i in sorted(slots) if slots[i]))


def spoken_text(section):
    """Apply exact whole-word pronunciation cues once, without rewriting captions."""
    text = section["text"]
    cues = section.get("pronunciations", {})
    require(isinstance(cues, dict), "Use a pronunciation map")
    if not cues:
        return text
    for word, reading in cues.items():
        require(
            isinstance(word, str)
            and word.isalpha()
            and isinstance(reading, str)
            and len(reading) <= 64
            and all(part.isalpha() for part in reading.split("-")),
            "Use a single word and a phonetic spelling with optional hyphens",
        )
        require(re.search(r"\b" + word + r"\b", text), f"Unused pronunciation for {word}")
    return re.sub(r"\b\w+\b", lambda m: cues.get(m[0], m[0]), text)


def voice_request(section):
    item = {
        "type": "text",
        "text": spoken_text(section),
        "annotations": [{"type": "speech_metadata", "style": DIRECTION + section["direction"]}],
    }
    return {
        "model": VOICE_MODEL,
        "store": False,
        "input": [{"type": "user_input", "content": [item]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": NARRATOR}]},
    }


def voice_file(root, section):
    return root / "voice" / (section["id"] + "-" + digest(voice_request(section))[:16] + ".wav")


def request_take(section, keys):
    require(keys, "Set GEMINI_API_KEY or a numbered Gemini key in the environment for narration.")
    body = voice_request(section)
    while keys:
        try:
            return post(
                "https://generativelanguage.googleapis.com/v1beta/interactions",
                {"x-goog-api-key": keys[0]},
                body,
            )
        except ProviderError as error:
            if error.status != 429:
                raise
            # Keep exhausted keys out of later sections in this recording run.
            keys.popleft()
            if keys:
                print(
                    f"{section['id']} reached Gemini quota (HTTP 429). Retrying with the next key.",
                    file=sys.stderr,
                )
    raise QuotaExhausted(
        f"Gemini quota exhausted (HTTP 429) for all configured keys at {section['id']}. "
        "Add a key with available quota or wait for a reset, then rerun the voice command."
    )


def voice_pcm(part):
    """Return mono samples from a Gemini WAV container or a legacy raw PCM take."""
    data = base64.b64decode(part["data"], validate=True)
    mime = part.get("mime_type", "").partition(";")[0].strip().lower()
    if data.startswith(b"RIFF") or mime in {"audio/wav", "audio/x-wav", "audio/wave"}:
        try:
            with wave.open(io.BytesIO(data), "rb") as source:
                require(
                    (source.getnchannels(), source.getsampwidth(), source.getframerate())
                    == (1, 2, 24000),
                    "Expected mono 24 kHz signed 16-bit WAV narration",
                )
                count = source.getnframes()
                data = source.readframes(count)
                require(len(data) == count * 2, "Incomplete Gemini WAV narration")
        except (EOFError, wave.Error, struct.error, RuntimeError) as error:
            raise ValueError("Invalid Gemini WAV narration") from error
    else:
        require(mime in {"", "audio/pcm", "audio/l16"}, "Unsupported narration audio type")
    require(len(data) > 4800 and len(data) % 2 == 0, "Invalid or too short PCM narration")
    return data


def narrate(root, only=None):
    from .spotting import checksum
    from .workflow import edits, enabled, require_work

    require_work(root, "voice.record", "voice")
    repairs = edits(root, "voice.record") if enabled(root) else []
    sections = film(root)["sections"]
    require(only is None or any(s["id"] == only for s in sections), "Unknown section")
    keys = gemini_keys()
    for section in sections:
        if only and section["id"] != only:
            continue
        out = voice_file(root, section)
        if out.is_file():
            repair = next(
                (r for r in reversed(repairs) if r.get("item") == section["id"] and "retake" in r),
                None,
            )
            if not repair or checksum(out) != repair["retake"]:
                continue
            # Keep the rejected original, even if the provider fails during a retake.
            archive = out.parent / "rejected" / (repair["request"] + ".wav")
            require(
                not archive.exists(),
                "This retake was already attempted. Inspect the returned audio before retrying.",
            )
            archive.parent.mkdir(exist_ok=True)
            out.replace(archive)
        require(len(sections) > 1, "Divide the script into at least two spoken sections before TTS")
        from orchestrator.store import paid

        require(
            keys, "Set GEMINI_API_KEY or a numbered Gemini key in the environment for narration."
        )
        with paid(root, "voice.record", "Narration " + section["id"]):
            reply = request_take(section, keys)
            parts = [
                p
                for s in reply["steps"]
                if s["type"] == "model_output"
                for p in s.get("content", [])
                if p["type"] == "audio"
            ]
            require(
                len(parts) == 1,
                "Expected exactly one audio part. Review the response format before continuing.",
            )
            pcm = voice_pcm(parts[0])
            out.parent.mkdir(parents=True, exist_ok=True)
            temp = out.with_suffix(".partial")
            with wave.open(str(temp), "wb") as w:
                w.setparams((1, 2, 24000, 0, "NONE", "NONE"))
                w.writeframes(pcm)
            temp.replace(out)
        print(section["id"], round(len(pcm) / 48000, 2), "s")


def jobs(root, shot=None):
    """Resolve base art first, then edits tied to the exact approved parent bytes."""
    from . import art_direction, workflow
    from .plan import ID, fields, number
    from .spotting import checksum

    directed = workflow.enabled(root)
    f = film(root)
    style = read(root, "style") if (root / "style.json").exists() else {}
    sections = {s["id"]: s for s in f["sections"]}
    scenes = read(root, "techniques")
    require(shot is None or any(v["id"] == shot for v in scenes), "Unknown shot")
    tasks = {}
    for scene in scenes:
        sid = scene["id"]
        if shot and shot != sid:
            continue
        if directed:
            art_direction.validate(root, scene)
        entries = art_direction.directed_images(root, scene) if directed else []
        for icon in scene.get("icons", []):
            # Unmigrated productions can still render their original artwork.
            if icon not in entries:
                entries.append(icon)
        sidecar = "shots/" + sid + ".art"
        legacy = len(entries)
        if (root / (sidecar + ".json")).exists():
            specs = read(root, sidecar)
            require(isinstance(specs, list), "Art requests must be an array")
            entries += specs
        require(
            directed or not entries or scene["mode"] in ("2d", "3d"),
            "Illustrations belong in animated shots",
        )
        names = set()
        for index, obj in enumerate(entries):
            fields(obj, "subject", "purpose")
            name = obj.get("id", f"icon{index + 1}" if index < legacy else "")
            require(
                ID.fullmatch(name) and name not in names,
                f"Invalid or duplicate artwork ID in {sid}",
            )
            names.add(name)
            parts = obj.get("parts", [])
            require(isinstance(parts, list), "Parts must be an ordered list")
            prompt = (
                f"Original editorial illustration of {obj['subject']}. Purpose: {obj['purpose']}. "
                f"Scene: {sections[scene['section']]['text']} Movement: {scene['movement']}. "
                f"Art direction: {f['illustration_style']}. Palette: {style.get('colors', {})}. "
                "Single complete subject on a transparent square canvas. Keep all edges visible "
                "with clear margins. No labels, branding, ground plane, frame or shadows outside the subject."
            )
            operation = obj.get("method", "generate") if directed else "generate"
            extra = {}
            if directed:
                extra["canvas"] = obj["canvas"]
                if "size" in obj:
                    extra["size"] = obj["size"]
                prompt = obj.get("prompt", "Reuse approved image unchanged")
                if operation in ("edit", "reuse"):
                    path = local(root, obj["reference"])
                    extra.update(reference=obj["reference"], reference_sha256=checksum(path))
                if operation == "edit":
                    prompt += " Preserve " + obj["preserve"]
            key = digest([operation, prompt, extra] if directed else prompt)[:24]
            parent = tasks.setdefault(
                key,
                {
                    "key": key,
                    "operation": operation,
                    "prompt": prompt,
                    "file": obj["reference"] if operation == "reuse" else f"art/{key}.png",
                    "scenes": [],
                    "bindings": [],
                    **extra,
                },
            )
            bind(parent, sid, name, [0.5, 0.5], bool(parts))
            parent_hash = (
                hashlib.sha256((root / parent["file"]).read_bytes()).hexdigest()
                if parts and cached(root, parent)
                else None
            )
            seen = set()
            for part in parts:
                fields(part, "id", "instruction")
                pid = part["id"]
                require(ID.fullmatch(pid) and pid not in seen, "Invalid or duplicate part ID")
                seen.add(pid)
                pivot = part.get("pivot", [0.5, 0.5])
                require(
                    isinstance(pivot, list)
                    and len(pivot) == 2
                    and all(number(n) and 0 <= n <= 1 for n in pivot),
                    "Use a normalized canvas pivot",
                )
                if parent_hash is None:
                    continue
                edit = (
                    f"Edit this exact reference. Return ONLY the {pid} layer. {part['instruction']} "
                    "Preserve the original canvas size, scale, coordinates, orientation, lighting, "
                    "materials and contour. Remove all other pieces to transparency. Restore hidden "
                    "surfaces of this piece where moving a joint would expose them. Do not center, "
                    "resize or crop the part. No text, extra props or contact sheet."
                )
                reference, reference_hash = parent["file"], parent_hash
                correction = obj.get("_part_edits", {}).get(pid) if directed else None
                if correction:
                    reference, reference_hash = correction["reference"], correction["sha256"]
                    edit = correction["prompt"] + " Preserve " + correction["preserve"]
                child_key = digest(
                    [key, parent_hash, edit, reference_hash]
                    if correction
                    else [key, parent_hash, edit]
                )[:24]
                job = tasks.setdefault(
                    child_key,
                    {
                        "key": child_key,
                        "operation": "edit",
                        "reference": reference,
                        "reference_sha256": reference_hash,
                        "file": f"art/{child_key}.png",
                        "prompt": edit,
                        "scenes": [],
                        "bindings": [],
                    },
                )
                bind(job, sid, name + "." + pid, pivot, False)
    return list(tasks.values())


def bind(job, scene, name, pivot, reference):
    if scene not in job["scenes"]:
        job["scenes"].append(scene)
    job["bindings"].append(
        {"scene": scene, "name": name, "pivot": pivot, "reference_only": reference}
    )


def verify_png(raw, reference=None, *, canvas="cutout"):

    from PIL import Image

    with Image.open(io.BytesIO(raw)) as image:
        require(
            image.format == "PNG"
            and min(image.size) >= 512
            and (image.mode == "RGBA" or (canvas == "plate" and image.mode == "RGB")),
            f"Expected an RGB or RGBA PNG plate or transparent RGBA cutout of at least 512 px per side for {canvas}",
        )
        if reference:
            with Image.open(reference) as parent:
                require(parent.size == image.size, "Keep the original parent canvas dimensions")
        if canvas == "plate":
            image.load()
            require(
                image.mode == "RGB" or image.getchannel("A").getextrema()[1] > 160,
                "Empty image plate",
            )
            return
        alpha = image.getchannel("A")
        require(
            alpha.getextrema()[0] < 10 and alpha.getextrema()[1] > 160,
            "Missing visible subject or transparent area",
        )
        x, y, r, b = alpha.point(lambda n: 255 if n >= 128 else 0).getbbox()
        require(x > 0 and y > 0 and r < image.width and b < image.height, "Subject touches frame")


def cached(root, job):
    p = root / job["file"]
    if not p.is_file() or not p.with_suffix(".json").is_file():
        return False
    record = json.loads(p.with_suffix(".json").read_text())
    if "reference" in job:
        ref = local(root, job["reference"])
        if (
            not ref.exists()
            or hashlib.sha256(ref.read_bytes()).hexdigest() != job["reference_sha256"]
        ):
            return False
    if job["operation"] == "reuse":
        return bool(record.get("model")) and record.get("sha256") == job["reference_sha256"]
    return (
        record.get("prompt") == job["prompt"]
        and bool(record.get("model"))
        and record.get("reference_sha256") == job.get("reference_sha256")
        and record.get("sha256") == hashlib.sha256(p.read_bytes()).hexdigest()
    )


def store_art(root, job, raw, model):
    require(job["operation"] != "reuse", "A reused image is read-only")
    if "reference" in job:
        require(
            local(root, job["file"]) != local(root, job["reference"]),
            "Never overwrite an edit reference",
        )
    require(model and str(model).strip(), "Name the image model")
    reference = root / job["reference"] if "reference" in job else None
    if reference:
        require(
            hashlib.sha256(reference.read_bytes()).hexdigest() == job["reference_sha256"],
            "Parent artwork changed",
        )
    verify_png(raw, reference, canvas=job.get("canvas", "cutout"))
    if "size" in job:
        from PIL import Image

        with Image.open(io.BytesIO(raw)) as image:
            require(job["size"] == f"{image.width}x{image.height}", "Use the directed canvas size")
    path = root / job["file"]
    if (root / "workflow/brief.json").exists():
        require(not cached(root, job), "Current artwork is read-only. Request a directed edit.")
        require(
            hashlib.sha256(raw).hexdigest() != job.get("reference_sha256"),
            "Edit returned the unchanged reference",
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    save(path.with_suffix(".json"), dict(job, model=model, sha256=hashlib.sha256(raw).hexdigest()))


def edit_image(headers, params, raw):
    """Send one PNG reference and one part instruction to the image edits endpoint."""
    import uuid

    boundary = "studio" + uuid.uuid4().hex
    data = bytearray()
    for key, value in params.items():
        data.extend(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'.encode()
        )
    data.extend(
        f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="reference.png"\r\nContent-Type: image/png\r\n\r\n'.encode()
    )
    data.extend(raw)
    data.extend(f"\r\n--{boundary}--\r\n".encode())
    return post(
        "https://api.openai.com/v1/images/edits",
        {**headers, "Content-Type": "multipart/form-data; boundary=" + boundary},
        bytes(data),
    )


def generate_art(root, job, model):
    require(job["operation"] in {"generate", "edit"}, "No provider call for registered reuse")
    headers = {"Authorization": "Bearer " + secret("OPENAI_API_KEY")}
    params = {
        "model": model,
        "prompt": job["prompt"],
        "size": job.get("size", "1024x1024"),
        "background": "opaque" if job.get("canvas") == "plate" else "transparent",
        "output_format": "png",
        "n": 1,
    }
    if job["operation"] == "edit":
        raw = local(root, job["reference"]).read_bytes()
        if "canvas" in job or (root / "workflow/brief.json").exists():
            from PIL import Image

            with Image.open(io.BytesIO(raw)) as image:
                require(
                    image.size in ((1024, 1024), (1536, 1024), (1024, 1536)),
                    "Use a registered 1024 square or 1536 by 1024 canvas in either orientation for API edits",
                )
                params["size"] = f"{image.width}x{image.height}"
        require(hashlib.sha256(raw).hexdigest() == job["reference_sha256"], "Parent source changed")
        reply = edit_image(headers, params, raw)
    else:
        reply = post("https://api.openai.com/v1/images/generations", headers, params)
    store_art(root, job, base64.b64decode(reply["data"][0]["b64_json"], validate=True), model)


def layer_index(root, scene):
    result = {}
    for j in jobs(root, scene):
        require(cached(root, j), f"Complete artwork for {scene} first")
        for binding in j["bindings"]:
            result[binding["name"]] = {**binding, "file": j["file"]}
    return result


def artwork(root, generate=False, imported=None, model=None, shot=None):
    locked(root, "techniques")
    from .workflow import enabled, require_work

    if (imported or generate) and enabled(root):
        require(shot, "Run artwork --shot for the assigned artwork job")
        require_work(root, shot + ".art", "visuals")
    if imported:
        key, path = imported
        job = next((q for q in jobs(root, shot) if q["key"] == key), None)
        require(job, "No current scene requests that artwork")
        store_art(root, job, Path(path).read_bytes(), model)
    if generate:
        # A reference edit may itself be the master for several registered part edits.
        while True:
            pending = [j for j in jobs(root, shot) if not cached(root, j)]
            if not pending:
                break
            for job in pending:
                require(job["operation"] != "reuse", "Missing approved artwork for reuse")
                from orchestrator.store import paid

                with paid(root, str(shot) + ".art", "Artwork " + str(shot)):
                    generate_art(root, job, model or "gpt-image-1.5")
                    require(cached(root, job), "Image generation did not produce a valid receipt")
    tasks = jobs(root, shot)
    pending = [j for j in tasks if not cached(root, j)]
    name = shot + ".art-requests" if shot else "art-requests"
    save(root / "out" / (name + ".json"), pending)
    for scene in read(root, "techniques"):
        sid = scene["id"]
        if (scene["mode"] in ("2d", "3d") or scene.get("visual_parts")) and (
            shot is None or sid == shot
        ):
            ready = not any(sid in j["scenes"] for j in pending)
            save(
                root / "out" / (sid + ".layers.json"),
                {"ready": ready, "layers": layer_index(root, sid) if ready else {}},
            )
    print(f"{len(tasks)} current artwork jobs, {len(pending)} pending")
    return pending


icons = artwork  # Compatibility with earlier project scripts.
