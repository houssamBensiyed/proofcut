"""Resolve a scene into a fixed implementation tree. Never invent new scene types."""

from . import recipes
from .direction import INDEX, details
from .plan import digest, read, require, save, validate

OPTIONS = {
    "2d": {
        "masks": "matte_geometry reveal_keys",
        "parallax": "planes offsets",
        "type": "copy font_size safe_bounds",
    },
    "3d": {
        "rig": "hierarchy limits skinning",
        "physics": "mass contacts solver_steps",
        "textures": "uv_mapping maps resolution",
        "atmosphere": "density falloff",
    },
    "footage": {"restoration": "defects corrections reference"},
    "evidence": {"redaction": "protected_regions mask_tracking"},
}
BASE = {
    "3d": {
        "subjects": {
            "geometry": "dimensions_meshes topology_bevels",
            "materials": "base_color roughness_metalness",
            "animation": "blocking_keyframes pivots_easing contact_constraints",
        },
        "environment": {
            "set": "units_axes layout scale_anchors occluders",
            "surfaces": "material_assignment reflections",
        },
        "cinematography": {
            "camera": {
                "movement": "positions_targets_frames interpolation",
                "lens": "fov clipping_planes",
            },
            "lighting": {
                "sources": "key_position_color_power fill_direction_intensity",
                "shadows": "contact_bias softness exposure",
            },
            "depth_of_field": "focus_plane aperture_blur_or_deep_focus",
        },
    },
    "2d": {
        "subjects": {
            "layers": "identities_bounds z_order anchors",
            "composition": "hierarchy alignment",
        },
        "background": {"design": "planes colors_textures negative_space"},
        "animation": {
            "timing": "cue_frames keyframes holds",
            "movement": "transform_pivots paths easing_overlaps",
        },
    },
    "footage": {
        "source": "exact_work locator date_context",
        "edit": "in_out crop continuity speed",
    },
    "evidence": {
        "source": "reference locator verbatim_context",
        "presentation": "region highlight_frames credit hold",
    },
}
STYLE = "palette_semantics font_paths_weights grid_safe_area contrast motion_rules"


def blank(tree):
    if isinstance(tree, str):
        return dict.fromkeys(tree.split(), "")
    return {k: blank(v) for k, v in tree.items()}


def resolve(scene):
    mode = scene["mode"]
    selected = {(c["category"], c["technique"]) for c in scene["choices"]}
    require(mode in BASE and selected <= INDEX.keys(), "Unknown mode or pyramid entry")
    options = scene.get("components", [])
    require(
        isinstance(options, list)
        and all(isinstance(x, str) for x in options)
        and len(set(options)) == len(options)
        and set(options) <= OPTIONS[mode].keys(),
        f"Choose distinct {mode} components from {sorted(OPTIONS[mode])}",
    )
    active = set(options)
    if mode == "2d":
        if any(code == "08" for code, _ in selected):
            active.add("type")
        if any(name in ("Masking", "Masking animation") for _, name in selected):
            active.add("masks")
        if ("03", "2.5D parallax") in selected:
            active.add("parallax")
        require(
            ("02", "Rack focus") not in selected, "Rack focus needs spatial or recorded material"
        )
    if mode == "3d" and scene.get("renderer") == "cinema":
        require(
            ("02", "Rack focus") not in selected and active.isdisjoint({"rig", "textures"}),
            "Choose standard for a focus pull, skinning or mapped artwork",
        )
    tree = blank(BASE[mode])
    if active:
        tree["components"] = {k: blank(OPTIONS[mode][k]) for k in sorted(active)}
    tree["techniques"] = {recipes.label(k): recipes.form(k) for k in recipes.keys(scene)}
    if "technique" in scene:
        _, inserts = recipes.layers(scene)
        if inserts:
            tree["insert_builds"] = {
                recipes.label(k): blank(
                    BASE[
                        {"spatial": "3d", "motion": "2d", "evidence": "evidence"}.get(
                            recipes.BOOK[k]["route"], "footage"
                        )
                    ]
                )
                for k in inserts
            }
            tree["assembly"] = {
                recipes.label(k): {
                    "box": [],
                    "first_frame": None,
                    "end_frame": None,
                    "z": None,
                    "opacity": None,
                }
                for k in inserts
            }
    tree["finish"] = blank("integration_steps proof_frames acceptance_test")
    return tree


def check(shape, value, context):
    require(
        isinstance(value, dict) and shape.keys() == value.keys(),
        f"{context} needs the generated fields",
    )
    for key, children in shape.items():
        if isinstance(children, dict):
            check(children, value[key], context + "." + key)
        elif children == "":
            details(value, context, key)


def forms(root, *, create=False, only=None):
    validate(root, "techniques")
    scenes = read(root, "techniques")
    require(not only or set(only) <= {s["id"] for s in scenes}, "Unknown shot")
    by_id = {s["id"]: s for s in scenes}
    templates = {}
    if any(s["mode"] == "2d" for s in scenes):
        templates["style"] = ("plans/style", blank(STYLE))
    for scene in scenes:
        sid = scene["id"]
        if only and sid not in only:
            continue
        tree = resolve(scene)
        from . import art_direction, workflow

        if workflow.enabled(root):
            from . import dialogue

            art_direction.validate(root, scene)
            dialogue.sources(root, scene)
        identity = digest(
            [
                {k: v for k, v in scene.items() if k != "responses"},
                tree,
                [recipes.BOOK[k] for k in recipes.keys(scene)],
            ]
        )[:20]
        templates["shot/" + sid] = (f"plans/shots/{sid}/{identity}", tree)
    results = {}
    for name, (base, shape) in templates.items():
        path = root / (base + ".json")
        if create:
            if not path.exists():
                save(path, shape)
            results[name] = base + ".json"
        else:
            require(path.is_file(), f"Run dependencies and have Astra complete {base}.json")
            value = read(root, base)
            check(shape, value, base)
            if name.startswith("shot/"):
                from .assembly import validate_placements

                scene = by_id[name[5:]]
                validate_placements(scene, value)
            results[name] = value
    return results
