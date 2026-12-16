"""Resolve a scene into a fixed implementation tree. Never invent new scene types."""

from .direction import INDEX, details
from .plan import digest, read, require, save, validate

# Each group supplies implementation leaves for every member of the existing catalog.
# One node per selected technique, even when the technique has several timed cues.
GROUPS = {
    "Real-World Media": "subject_location source_in_out continuity",
    "Archival Media": "collection_locator date_context restoration_limits",
    "Historical Evidence": "document_locator exact_excerpt surrounding_context",
    "Digital Evidence": "capture_date source_region redactions",
    "AI-Generated Media": "reference_boundaries generation_steps disclosure",
    "Reconstructed Media": "known_vs_inferred period_details disclosure",
    "Human Recordings": "speaker_identity consent_context quote_boundaries",
    "Camera Framing": "subject_coverage negative_space safe_crop",
    "Camera Perspectives": "sightline horizon occlusions",
    "Camera Movement": "start_end_targets timing velocity_settle",
    "Time Manipulation": "source_rate time_mapping interpretation_limits",
    "Image Animation": "source_layers pivots displacement_limits",
    "Advanced Animation": "moving_parts constraints timed_poses",
    "Visual Restoration": "defect_mask reference detail_preservation",
    "Geographic Visualization": "map_source projection_extent landmarks",
    "Data Visualization": "data_source_units scale_baseline marks_labels",
    "Structural Visualization": "nodes relationships reveal_order",
    "Technical Visualization": "reference_dimensions mechanism state_changes",
    "Document Techniques": "verbatim_excerpt highlight_bounds reading_hold",
    "Investigative Techniques": "claim_links evidence_priority annotation_path",
    "Digital Techniques": "screen_bounds source_timestamp focus_region",
    "Comparison Techniques": "common_reference aligned_regions difference_reveal",
    "Environmental Scenes": "place_time foreground_background continuity",
    "Human-Centered Scenes": "subject_action gesture_context identity_limits",
    "Interview Scenes": "speaker quote_in_out identification",
    "Presenter Scenes": "position eyeline demonstration",
    "Historical Scenes": "date_evidence period_cues reconstruction_boundary",
    "Object-Focused Scenes": "scale surface_details revealing_action",
    "Explanatory Scenes": "cause_effect steps reading_order",
    "Investigative Scenes": "question evidence_chain uncertainty",
    "Conceptual and Emotional Scenes": "visual_analogy shape_language payoff",
    "Introduction": "opening_image question payoff_link",
    "Context Building": "prior_knowledge new_fact visual_anchor",
    "Curiosity": "withheld_information visible_clue resolution_time",
    "Suspense": "setup delay reveal",
    "Chronology": "time_anchor time_shift orientation_cue",
    "Emotional Storytelling": "emotional_turn visual_contrast restraint",
    "Revelation": "concealment reveal_frame consequence",
    "Reflection and Conclusion": "callback final_image hold_duration",
    "Structural Typography": "exact_copy hierarchy entrance_hold_exit",
    "Animated Typography": "words emphasis_frames easing",
    "Informational Typography": "copy placement readable_duration",
    "Supporting Typography": "transcript_or_source safe_area contrast",
    "Visual Composition": "layer_order bounds visual_relationship",
    "Editing Techniques": "out_frame in_frame match_point",
    "Standard Transitions": "cut_frame handles opacity_curve",
    "Cinematic Transitions": "shared_landmark velocity timing",
    "Graphic Transitions": "mask_shape path timing",
    "Spatial Transitions": "anchor scale_curve continuity",
    "Creative Transitions": "texture blend_curve duration",
    "Audio-Driven Transitions": "sound_source lead_or_tail edit_frame",
    "Realistic Styles": "reference contrast palette",
    "Historical Styles": "era_reference texture authenticity_limits",
    "Illustrative Styles": "shape_rules palette surface",
    "Technical Styles": "edge_rules density color_semantics",
    "Narration": "speaker phrase delivery",
    "Music": "emotional_target entry_exit speech_space",
    "Environmental Audio": "place perspective duration",
    "Foley": "contact_material sync_event decay",
    "Sound Effects": "event transient tail",
    "Historical Audio": "recording_locator quote_limits context",
    "Dramatic Audio": "purpose onset release",
    "Audio Editing": "source target_level envelope",
}
SPECIAL = {
    "Route animation": "waypoints trace_frames marker_registration",
    "Animated maps": "boundary_date label_priority",
    "Bar charts": "zero_line bar_width_order",
    "Line charts": "sample_intervals missing_values",
    "2.5D parallax": "layer_speeds occlusion_repairs",
    "Particle animation": "emitter seed lifetime",
    "Morphing": "corresponding_points interpolation",
    "3D object showcases": "detail_scale silhouette_views",
    "Rack focus": "near_far_marks transfer_frames",
}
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
    tree["techniques"] = {}
    for key in sorted(selected):
        group = INDEX[key]
        tree["techniques"][f"{key[0]} / {group} / {key[1]}"] = blank(
            GROUPS[group] + " " + SPECIAL.get(key[1], "")
        )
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
        else:
            details(value, context, key)


def forms(root, *, create=False, only=None):
    validate(root, "techniques")
    scenes = read(root, "techniques")
    require(not only or set(only) <= {s["id"] for s in scenes}, "Unknown shot")
    templates = {}
    if any(s["mode"] == "2d" for s in scenes):
        templates["style"] = ("plans/style", blank(STYLE))
    for scene in scenes:
        sid = scene["id"]
        if only and sid not in only:
            continue
        tree = resolve(scene)
        identity = digest([{k: v for k, v in scene.items() if k != "responses"}, tree])[:20]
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
            results[name] = value
    return results
