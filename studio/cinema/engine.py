"""Cinema rendering and provenance checks for production shots."""

import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ..plan import ID, digest, local, locked, read, require, save
from ..render_specs import check_design
from ..spotting import checksum

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
DIMS = (1920, 1080)


def configuration(root, scene):
    sid = scene["id"]
    require(ID.fullmatch(sid) and scene["mode"] in ("2d", "3d"), "Choose an animation shot")
    path = "shots/" + sid
    spatial = scene["mode"] == "3d"
    spec = read(root, path + (".scene" if spatial else ".motion"))
    require(spec.get("renderer") == "cinema", "Select the cinema renderer in the shot recipe")
    check_design(spec)
    if "renderers" in scene:
        require("cinema" in scene["renderers"], "Cinema outside assignment")
    if not spatial:
        keys = {"renderer", "design", "images", "art_scene", "proof"}
        if spec.get("design") == "playback":
            keys.add("frameOffset")
        else:
            keys.update(("layers", "tracks", "paper", "palette", "palette_tokens", "wipes"))
        require(spec.keys() <= keys, f"Unsupported Cinema properties {sorted(spec.keys() - keys)}")
    bindings = spec.get("palette_tokens", {})
    if bindings:
        require(
            isinstance(bindings, dict) and set(bindings.values()) <= set(scene.get("tokens", [])),
            "Bind only assigned palette tokens",
        )
        tokens = read(root, "identity")["tokens"]
        spec["palette"] = {**spec.get("palette", {}), **{k: tokens[v] for k, v in bindings.items()}}
    cfg = {"spec": spec}
    if spatial:
        from ..three import reject_wipes

        cfg.update(camera=read(root, path + ".camera"), lights=read(root, path + ".lights"))
        reject_wipes(cfg)
        require(not {"palette_tokens", "palette"}.intersection(spec), "Use materials for 3D color")
    if scene.get("renderer"):
        require(scene["renderer"] == spec["renderer"], "Renderer differs from approved direction")
    return cfg


def signature(root, scene):
    cfg = configuration(root, scene)
    sources = [
        BASE / "package-lock.json",
        BASE / "pyproject.toml",
        HERE / "textures.py",
        HERE / "engine.py",
        HERE / "ink.py",
        HERE.parent / "layers.py",
        HERE.parent / "motion2d.py",
    ]
    if scene["mode"] == "3d":
        sources += [HERE / "gl.py", *sorted((HERE / "shaders").glob("*"))]
        sources += [BASE / "tools" / f for f in ["cinema.mjs", "three-set.mjs", "three-rig.mjs"]]
        sources += sorted((BASE / "tools/designs").glob("*.mjs"))
    sources.append(HERE / "layout.py")
    if cfg["spec"].get("design") == "playback":
        sources.append(HERE / "playback.py")
    assets = {name: checksum(local(root, name)) for name in cfg["spec"].get("images", {}).values()}
    return digest(
        {
            "scene": scene,
            "recipe": cfg,
            "assets": assets,
            "runtime": {str(f.relative_to(BASE)): checksum(f) for f in sources},
        }
    )


def render(root, scene, mode="render"):
    from . import ink, textures

    sid = scene["id"]
    config = configuration(root, scene)
    spec = config["spec"]
    count = round(scene["end"] * 24) - round(scene["start"] * 24)
    require(count > 0, "Shot needs at least one frame")
    spatial = scene["mode"] == "3d"
    label = scene.get("disclosure", "") if spatial else ""
    require(not spatial or label, "Include a reconstruction disclosure")
    design = spec.get("design", "layout")
    offset = spec.get("frameOffset", 0)
    require(type(offset) is int and offset >= 0, "Use a nonnegative integer frameOffset")
    if design == "playback" or spec.get("model") == "turntable":
        from .layout import validated_images

        validated_images(root, spec)
        if design == "playback":
            require(not spatial and offset + count <= 360, "Signal path must fit frames 0–359")
            require("label" in spec.get("images", {}), "Missing label image")
    key = signature(root, scene)
    dest = root / "shots"
    dest.mkdir(exist_ok=True, parents=True)
    output = local(root, f"shots/{sid}.mp4")
    receipt = output.with_suffix(".render.json")
    if mode == "render" and output.exists() and receipt.is_file():
        cached = json.loads(receipt.read_text())
        if cached.get("signature") == key and cached.get("clip") == checksum(output):
            print("Reusing", output, flush=True)
            return output
    if design == "playback":
        from .playback import renderer

        draw = renderer(local(root, spec["images"]["label"]))
    else:
        from .layout import layout

        draw = layout(root, spec, count, spatial)
    if spatial:
        from .gl import check_light, compile_set, renderer

        check_light(config["lights"])
    if mode == "check":
        if spatial:
            compile_set(spec, config["camera"], count)
        print(sid, count, "frames checked")
        return
    with TemporaryDirectory(dir=dest) as td:
        work = Path(td)
        textures.fonts(work)
        if not spatial or spec.get("plates"):
            textures.plates(work)
        ink.start(work)
        ctx = None
        if spatial:
            textures.surfaces(work)
            if spec.get("model") == "turntable" and "label" in spec.get("images", {}):
                shutil.copyfile(local(root, spec["images"]["label"]), work / "label.png")
            raster, ctx = renderer(**config, count=count, assets=work)

        def image(i):
            clock = i + offset if design == "playback" else i
            return ink.frame(clock, raster(i) if spatial else None, draw, label)

        try:
            if mode == "proof":
                from PIL import Image

                for i in sorted(
                    {0, count // 4, count // 2, 3 * count // 4, count - 1, *spec.get("proof", [])}
                ):
                    require(isinstance(i, int) and 0 <= i < count, "Proof frame outside shot")
                    path = dest / f"{sid}-{i:04}.png"
                    Image.frombytes("RGBA", DIMS, image(i)).save(path)
                    print(path, flush=True)
                return
            temp = work / "clip.mp4"
            cmd = [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgba",
                "-s",
                "1920x1080",
                "-r",
                "24",
                "-i",
                "-",
                "-an",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "16",
                "-pix_fmt",
                "yuv420p",
                "-threads",
                "3",
                "-g",
                "48",
                "-video_track_timescale",
                "24000",
                str(temp),
            ]
            with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
                try:
                    for i in range(count):
                        proc.stdin.write(image(i))
                        if i % 48 == 0:
                            print(sid, i, "/", count, flush=True)
                finally:
                    proc.stdin.close()
                require(proc.wait() == 0, "Encoding failed")
            require(
                signature(root, scene) == key, "Inputs changed during render. Run this shot again."
            )
            temp.replace(output)
            save(
                receipt,
                {"signature": key, "clip": checksum(output), "frames": count, "renderer": "cinema"},
            )
            return output
        finally:
            if ctx:
                ctx.release()


def production(root, sid, mode="render"):
    from ..workflow import render_ready

    scene = next((s for s in read(root, "techniques") if s["id"] == sid), None)
    require(scene, "Choose a scene on the timeline")
    if mode != "check":
        locked(root, "techniques")
        render_ready(root, sid)
    return render(root, scene, mode)


def verify_motion(root, scene, shot):
    """Check both animation paths while retaining unqueued legacy footage."""
    from ..three import fresh
    from ..workflow import enabled

    sid = scene["id"]
    name = f"shots/{sid}"

    def optional(suffix):
        return read(root, name + suffix) if local(root, name + suffix + ".json").exists() else {}

    current = optional(".motion").get("renderer") == "cinema"
    if (
        scene.get("renderer") == "cinema"
        or current
        or (shot["file"] == name + ".mp4" and optional(".render").get("renderer") == "cinema")
    ):
        require(
            current
            and shot["file"] == name + ".mp4"
            and shot["offset"] == 0
            and fresh(root, sid, signature(root, scene)),
            f"Missing or stale 2D render for {sid}. Run python -m studio render PROJECT {sid}",
        )
    elif enabled(root) or optional(".render").get("renderer") == "standard":
        from ..motion2d import standard_signature

        require(
            shot["file"] == name + ".mp4"
            and shot["offset"] == 0
            and optional(".render").get("renderer") == "standard"
            and fresh(root, sid, standard_signature(root, scene)),
            f"Missing or stale 2D render for {sid}. Run python -m studio.motion2d PROJECT {sid}",
        )
