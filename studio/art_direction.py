"""Astra chooses production methods before the independent direction seal."""

from . import recipes
from .direction import details
from .plan import ID, digest, local, number, read, require, save
from .spotting import checksum

IMAGE_METHODS = {"generate", "edit", "reuse"}
# Illustration work goes to the image model. Accurate text, measured marks and
# actual geometry remain editable in the renderer. Records retain their sources.
METHODS = {
    "subject": IMAGE_METHODS,
    "prop": IMAGE_METHODS,
    "illustration": IMAGE_METHODS,
    "texture": IMAGE_METHODS,
    "background": IMAGE_METHODS,
    "record": {"source"},
    "footage": {"source"},
    "audio": {"source"},
    "text": {"native"},
    "data": {"native"},
    "geometry": {"native"},
    "layout": {"native"},
}
CANVASES = {"cutout", "plate"}


def images(scene):
    return [p for p in scene.get("visual_parts", []) if p["method"] in IMAGE_METHODS]


def validate(root, scene):
    """Return the exact hashes of external image references reviewed by Astra."""
    sid = scene["id"]
    parts = scene.get("visual_parts")
    require(
        isinstance(parts, list) and parts, f"{sid} needs Astra's visual_parts production decisions"
    )
    require(
        not scene.get("icons"),
        f"{sid} move icons into visual_parts with Astra's image instructions",
    )
    require(
        not (root / f"shots/{sid}.art.json").exists(),
        f"{sid} move artist requests into the sealed visual_parts plan",
    )
    extras = recipes.layers(scene)[1] if "guides" not in scene else []
    names = set()
    references = {}
    for part in parts:
        details(part, sid, "id", "kind", "method", "subject", "purpose", "why")
        name, kind, method = part["id"], part["kind"], part["method"]
        require(ID.fullmatch(name) and name not in names, f"{sid} invalid or duplicate part {name}")
        names.add(name)
        require(
            method in METHODS.get(kind, ()),
            f"{sid}.{name} choose a supported method for {kind}. Illustrations require the image model",
        )
        require(
            not any(k.startswith("_") or k == "reference_sha256" for k in part),
            "Reference hashes and revisions belong to the queue",
        )
        if method not in IMAGE_METHODS:
            details(part, name, "implementation")
            require(
                not any(
                    k in part
                    for k in ("parts", "prompt", "reference", "placement", "canvas", "preserve")
                ),
                f"{name} conflicting art methods",
            )
            continue
        if "layer" in part:
            require(
                isinstance(part["layer"], list) and tuple(part["layer"]) in extras,
                f"{name} unknown insert",
            )
        if "size" in part:
            require(
                method == "generate" and part["size"] in ("1024x1024", "1536x1024", "1024x1536"),
                "Choose a supported canvas size for a new image. Edits inherit the original size.",
            )
        require(part.get("canvas") in CANVASES, f"{name} set canvas to cutout or plate")
        if method in {"edit", "reuse"}:
            details(part, name, "reference")
            ref = local(root, part["reference"])
            require(
                ref.suffix.lower() == ".png" and ref.is_file(),
                f"{name} needs an existing PNG reference",
            )
            from PIL import Image

            with Image.open(ref) as source:
                require(source.format == "PNG", f"{name} needs a valid PNG reference")
                source.verify()
            references[name] = checksum(ref)
            if method == "reuse":
                require(
                    ref.parent == (root / "art").resolve() and ref.with_suffix(".json").exists(),
                    f"{name} reuse registered model artwork only",
                )
                receipt = read(ref.parent, ref.stem)
                require(
                    receipt.get("model") and receipt.get("sha256") == references[name],
                    f"{name} unverified image receipt",
                )
                require("prompt" not in part, f"{name} use edit when changes are needed")
                require(
                    receipt.get("canvas", "cutout") == part["canvas"],
                    f"{name} edit the reference to change its canvas type",
                )
            else:
                details(part, name, "preserve")
        else:
            require("reference" not in part, f"{name} choose edit for an existing reference")
        if method != "reuse":
            details(part, name, "prompt")
        children = part.get("parts", [])
        require(isinstance(children, list), f"{name} parts must be an array")
        seen = set()
        for child in children:
            details(child, name, "id", "instruction")
            pid = child["id"]
            require(
                ID.fullmatch(pid) and pid not in seen, f"{name} duplicate or invalid split layer"
            )
            seen.add(pid)
            pivot = child.get("pivot")
            require(
                isinstance(pivot, list)
                and len(pivot) == 2
                and all(number(n) and 0 <= n <= 1 for n in pivot),
                f"{name}.{pid} needs a normalized pivot",
            )
        if "placement" in part:
            from .assembly import check_box

            require(
                not children and "layer" not in part,
                "Use a single registered plate for a direct overlay",
            )
            check_box(scene, part["placement"])
        else:
            if "layer" in part:
                require(
                    recipes.BOOK[tuple(part["layer"])]["route"] in ("motion", "spatial"),
                    "Image bindings need an animated insert or a direct placement",
                )
            else:
                require(
                    scene["mode"] in ("2d", "3d"),
                    "Place the illustration over the original source with an explicit placement",
                )
    if "guides" not in scene and {
        ("01", "AI-generated images"),
        ("03", "Illustration animation"),
    }.intersection(recipes.keys(scene)):
        require(images(scene), f"{sid} requires a directed image job")
    return references


def request_art(root, job, answer):
    """Apply an Astra proposal to the draft only. A new shot plan and seal are required."""
    from .assignments import ASTRA, expected

    sid = job["inputs"].get("shot")
    require(
        job["kind"] == "implementation_plan" and sid and expected(job["role"]) == ASTRA,
        "Only an Astra shot planner can submit an art_request",
    )
    part = answer["art_request"]
    details(part, sid, "id", "kind", "method")
    require(part["method"] in IMAGE_METHODS, "Request generate, edit or reuse for artwork")
    scenes = read(root, "techniques")
    scene = next(s for s in scenes if s["id"] == sid)
    before = digest(scene)
    parts = scene["visual_parts"]
    for i, old in enumerate(parts):
        if old["id"] == part["id"]:
            require(
                old["method"] in IMAGE_METHODS,
                "Preserve native and source parts. Add a separate image",
            )
            require(old != part, "The artwork is already in the approved plan")
            parts[i] = part
            break
    else:
        parts.append(part)
    references = validate(root, scene)
    # No completion receipt is issued. Changing the scene invalidates the previous
    # seal and maps this shot to a new dependency form, preserving the old plans.
    save(
        root / "workflow/art-requests" / (digest(job) + ".json"),
        {
            "agent": answer["agent"],
            "shot": sid,
            "task": job["name"],
            "before": before,
            "after": digest(scene),
            "part": part,
            "references": references,
        },
    )
    save(root / "techniques.json", scenes)


def check_bindings(root, scene, layer=None, render_id=None):
    """A registered file sitting unused in the project cannot satisfy a shot."""
    expected = {p["id"] for p in images(scene) if "placement" not in p and p.get("layer") == layer}
    if not expected:
        return
    from .assets import layer_index

    index = layer_index(root, scene["id"])
    names = {k for k, v in index.items() if k.split(".")[0] in expected and not v["reference_only"]}
    require(names, "Missing approved image layers")
    base = "shots/" + (render_id or scene["id"])
    mode = (
        scene["mode"]
        if layer is None
        else ("3d" if recipes.BOOK[tuple(layer)]["route"] == "spatial" else "2d")
    )
    spec = read(root, base + (".motion" if mode == "2d" else ".scene"))
    if spec.get("renderer") == "cinema":
        require(spec.get("art_scene") == scene["id"], "Use the approved artwork owner")
        used = {
            item["source"]
            for item in spec.get("layers", [])
            if item["kind"] == "image"
            and spec.get("images", {}).get(item["source"])
            == index.get(item["source"], {}).get("file")
        }
        if (
            (
                (mode == "3d" and spec.get("model") == "turntable")
                or (mode == "2d" and spec.get("design") == "playback")
            )
            and "label" in names
            and spec.get("images", {}).get("label") == index["label"]["file"]
        ):
            used.add("label")
    elif mode == "3d":
        used = set(spec.get("textures", {}).values())
    else:
        route = "points" in spec and "tracks" not in spec
        frame = spec if route else read(root, base + ".frame")
        plates = {p["id"] for p in images(scene) if p["canvas"] == "plate"}
        used = {name for name in names & plates if index[name]["file"] == frame.get("plate")}
        if route:
            from .motion2d import route_icon

            icon = route_icon(root, scene, spec)
            used.update(name for name in names - plates if index[name]["file"] == icon)
        else:
            used.update(item.get("art") for item in frame["layers"])
    require(names <= used, f"Bind all directed artwork in {base}: {sorted(names - used)}")


def image_brief(root, scene):
    """Scope fixes to the artwork decisions and original bytes, independent of timing edits."""
    return digest(
        [
            scene["id"],
            images(scene),
            {
                part["id"]: checksum(local(root, part["reference"]))
                for part in images(scene)
                if part.get("reference")
            },
        ]
    )


def directed_images(root, scene):
    """Review corrections edit the returned pixels, never regenerate a similar subject."""
    from .workflow import edits

    decisions = {p["id"]: dict(p) for p in images(scene)}
    brief = image_brief(root, scene)
    for request in edits(root, scene["id"] + ".art"):
        edit = request.get("image_edit")
        if not edit or edit.get("brief") != brief:
            continue
        key, _, child = edit["id"].partition(".")
        if child:
            decisions[key].setdefault("_part_edits", {})[child] = edit
        else:
            # A new master supersedes previous edits to pieces of the old master.
            decisions[key].pop("_part_edits", None)
            decisions[key].pop("size", None)
            decisions[key].update(
                method="edit",
                reference=edit["reference"],
                reference_sha256=edit["sha256"],
                prompt=edit["prompt"],
                preserve=edit["preserve"],
            )
    for part in decisions.values():
        if part.get("reference"):
            current = checksum(local(root, part["reference"]))
            require(
                current == part.get("reference_sha256", current),
                "Restore the exact artwork used for the correction",
            )
            part["reference_sha256"] = current
        for child in part.get("_part_edits", {}).values():
            require(
                checksum(local(root, child["reference"])) == child["sha256"],
                "Restore the reviewed piece",
            )
    return list(decisions.values())


def bind_correction(root, target, answer):
    from .assets import layer_index

    sid = target.removesuffix(".art")
    scene = next(s for s in read(root, "techniques") if s["id"] == sid)
    edit = answer.get("image_edit")
    details(edit, target, "id", "prompt", "preserve")
    index = layer_index(root, sid)
    require(edit["id"] in index, "Specify a directed master or split image ID")
    path = index[edit["id"]]["file"]
    answer["image_edit"] = {
        **{k: edit[k] for k in ("id", "prompt", "preserve")},
        "reference": path,
        "sha256": checksum(local(root, path)),
        "brief": image_brief(root, scene),
    }
