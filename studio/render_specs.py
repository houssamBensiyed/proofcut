"""Keep creative render inputs under Astra's control, including on retries."""

from .plan import digest, local, number, read, require, save

SHOT_FILES = (".scene.json", ".lights.json", ".camera.json", ".frame.json", ".motion.json")


def form(outputs):
    """Only authored data. Never prefill a proof, a render receipt or a media index."""
    return {
        path: {}
        for path in outputs
        if path == "style.json"
        or (path.startswith("shots/") and path.endswith(SHOT_FILES))
        or (path.startswith("out/components/") and path.endswith(".json"))
    }


def quality_checks(data, paths):
    """Ask for decisions, implementation evidence and independent observations."""
    scene = data.get("virtual") or data.get("scene", {})
    if scene.get("mode") == "2d" and any(p.endswith(".motion.json") for p in paths):
        return {
            "2D/subject": "",
            "2D/change in the subject visible without labels": "",
            "2D/cue timing and reading hold": "",
        }
    if scene.get("mode") != "3d":
        return {}
    checks = []
    for path in paths:
        if path.endswith(".scene.json"):
            checks += ["reference scale and silhouette", "material detail at closest approach"]
        if path.endswith(".lights.json"):
            checks += ["motivated light and contact shadows", "highlight and silhouette separation"]
        if path.endswith(".camera.json"):
            checks += ["lens and focus behavior", "parallax, occlusion and settled framing"]
    if any(p.startswith("shots/") and p.endswith(".mp4") for p in paths):
        checks += ["story beat visible in motion", "surface detail and scale across the cut"]
    return dict.fromkeys(("3D/" + check for check in checks), "")


def vector(value):
    return isinstance(value, list) and len(value) == 3 and all(map(number, value))


def check_camera(spec, cinema):
    if not cinema:
        require("cuts" not in spec, "Standard camera needs one keys track")
    require(("cuts" in spec) != ("keys" in spec), "Specify either cuts or camera keys")
    cuts = spec.get("cuts", [spec])
    require(isinstance(cuts, list) and cuts, "Specify the camera track")
    for cut in cuts:
        keys = cut.get("keys") if isinstance(cut, dict) else None
        require(isinstance(keys, list) and keys, "Specify camera keys")
        previous = -1
        for key in keys:
            require(
                isinstance(key, dict)
                and type(key.get("frame")) is int
                and key["frame"] > previous
                and (previous >= 0 or key["frame"] == 0)
                and vector(key.get("position"))
                and vector(key.get("look"))
                and key["position"] != key["look"]
                and number(key.get("fov"))
                and 5 < key["fov"] < 130,
                "Specify camera frame, position, look and fov",
            )
            previous = key["frame"]
            optics = {"focus", "aperture", "maxblur"}
            if cinema:
                require(
                    not optics.intersection(key),
                    "Cinema uses sharp optics. Request standard for depth of field",
                )
            else:
                require(
                    all(number(key.get(field)) for field in optics)
                    and key["focus"] > 0
                    and key["aperture"] >= 0
                    and 0 <= key["maxblur"] <= 0.04,
                    "Astra must specify focus, aperture and maxblur on every key",
                )


def check_design(spec):
    require(spec.get("design", "layout") in ("layout", "playback"), "Unknown graphic design")
    require(not spec.get("environment"), "Specify lighting in the shot's lights file")


def validate(job, specs):
    """A planner must supply the actual renderer values for exactly the assigned files."""
    expected = form(job["inputs"]["deliverables"])
    require(
        isinstance(specs, dict) and specs.keys() == expected.keys(),
        "Supply every assigned render_specs path only",
    )
    scene = job["inputs"].get("virtual") or job["inputs"].get("scene", {})
    for filename, spec in specs.items():
        require(
            isinstance(spec, dict) and spec, f"Astra must supply a complete object for {filename}"
        )
        digest(spec)  # reject non-finite values before storing a receipt
        if not filename.startswith("shots/"):
            continue
        require(
            "draw" not in spec,
            f"{filename} uses an unsupported draw callback. "
            "Use native renderer data. Do not substitute a project script.",
        )
        if filename.endswith((".scene.json", ".motion.json")):
            require(
                spec.get("renderer", "standard") == scene.get("renderer", "standard"),
                "Renderer differs from approved direction",
            )
            check_design(spec)
        if (
            filename.endswith(".motion.json")
            and spec.get("renderer") == "cinema"
            and spec.get("design", "layout") == "layout"
        ):
            from .layers import verify_tracks

            layers, tracks = spec.get("layers"), spec.get("tracks")
            require(
                isinstance(layers, list)
                and layers
                and isinstance(tracks, dict)
                and all(isinstance(x, dict) and isinstance(x.get("id"), str) for x in layers),
                f"{filename} needs native cinema layers and tracks",
            )
            count = round(scene["end"] * 24) - round(scene["start"] * 24)
            try:
                verify_tracks(layers, tracks, count)
            except (TypeError, KeyError, IndexError, AttributeError) as exc:
                raise ValueError(f"Malformed tracks in {filename}") from exc
        if filename.endswith(".scene.json"):
            require(
                sum(bool(spec.get(k)) for k in ("objects", "model", "file")) == 1,
                "Specify one authored set, registered model or GLB",
            )
        if filename.endswith(".camera.json"):
            check_camera(spec, scene.get("renderer") == "cinema")
        if filename.endswith(".lights.json"):
            require(number(spec.get("exposure")) and spec["exposure"] > 0, "Specify exposure")
            if scene.get("renderer") == "cinema":
                require(
                    vector(spec.get("direction"))
                    and any(spec["direction"])
                    and number(spec.get("span"))
                    and spec["span"] > 0
                    and vector(spec.get("color"))
                    and vector(spec.get("fill")),
                    "Specify the cinema key direction, span, color and fill",
                )
            else:
                lights = spec.get("lights")
                require(
                    isinstance(lights, list)
                    and lights
                    and all(
                        isinstance(light, dict)
                        and light.get("type") in ("spot", "point", "directional", "hemisphere")
                        and light.get("color")
                        and vector(light.get("position"))
                        and number(light.get("intensity"))
                        and light["intensity"] >= 0
                        for light in lights
                    )
                    and any(light["intensity"] for light in lights),
                    "Specify each light's type, color, position and intensity",
                )


def assets(specs):
    """Keep a referenced file's bytes tied to its plan even if its path stays the same."""
    for name, spec in specs.items():
        if not name.startswith("shots/"):
            continue
        for field in ("file", "plate"):
            if field in spec:
                yield spec[field]
        if "images" in spec:
            require(isinstance(spec["images"], dict), "Specify images by name")
            yield from spec["images"].values()


def assigned(job):
    return job["inputs"].get("implementation_plan", {}).get("render_specs", {})


def verify(root, job):
    """Reject missing, extra and substituted values, including a bool in place of a number."""
    for name, expected in assigned(job).items():
        local(root, name)
        require(
            digest(read(root, name[:-5])) == digest(expected),
            f"{name} differs from Astra's render_specs. Run apply-plan or clarify the assignment.",
        )


def apply(root, task):
    """Materialize only this pending worker's exact issued files. Never sign off work."""
    from .workflow import pending

    job, _, _ = pending(root, task)
    specs = assigned(job)
    require(specs and specs.keys() == form(job["outputs"]).keys(), "No assigned render_specs")
    paths = {name: local(root, name) for name in specs}
    for name, path in paths.items():
        require(path == root.resolve() / name, "Refusing a redirected recipe path")
    for name, path in paths.items():
        save(path, specs[name])
    verify(root, job)
    return list(paths)
