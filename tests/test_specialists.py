"""The two visual roles are the only registered paths into picture production."""

import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from studio import assignments, routing, specialists


class Registry(unittest.TestCase):
    def test_exact_registry(self):
        routes = routing.profiles()
        self.assertEqual(set(assignments.catalog()), set(routes))
        self.assertEqual(routing.VISUAL_ROLES, {"astra_scene", "astra_orchestrator"})
        for role in routing.VISUAL_ROLES:
            self.assertEqual(routes[role], {"model": assignments.ASTRA, "effort": "high"})
        self.assertEqual(
            {k for k, v in routes.items() if v["model"] == assignments.TERRA},
            {"narrator", "researcher", "finishing_editor", "music_marker", "sfx_marker"},
        )

    def test_no_resolution_of_retired_profiles(self):
        for role in ("scene_director", "motion_3d", "t04_technical_diagrams_worker"):
            with self.assertRaisesRegex(ValueError, "Unknown specialist"):
                assignments.resolve(role, routing.profiles())

    def test_nested_or_extra_profile_blocks_issuance(self):
        with tempfile.TemporaryDirectory() as scratch:
            profiles = Path(scratch) / "agents"
            shutil.copytree(specialists.ROOT / ".codex/agents", profiles)
            (profiles / "techniques").mkdir()
            shutil.copy(profiles / "narrator.toml", profiles / "techniques/narrator.toml")
            with self.assertRaisesRegex(ValueError, "Unregistered"):
                routing.profiles(profiles)

    def test_no_fallback_for_missing_or_misconfigured_owner(self):
        with tempfile.TemporaryDirectory() as scratch:
            folder = Path(scratch) / "agents"
            shutil.copytree(specialists.ROOT / ".codex/agents", folder)
            path = folder / "astra_scene.toml"
            profile = path.read_text()
            path.rename(path.with_suffix(".old"))
            with self.assertRaisesRegex(ValueError, "Missing.*astra_scene"):
                routing.profiles(folder)
            path.write_text(profile.replace(assignments.ASTRA, assignments.TERRA))
            with self.assertRaisesRegex(ValueError, "Invalid model"):
                routing.profiles(folder)

    def test_write_only_updates_documentation(self):
        with (
            tempfile.TemporaryDirectory() as scratch,
            patch.object(specialists, "ROOT", Path(scratch)),
            patch("sys.argv", ["specialists", "--write"]),
        ):
            (Path(scratch) / "docs").mkdir()
            specialists.main()
            self.assertEqual(len(list(Path(scratch).rglob("*.toml"))), 0)
            self.assertIn("Spatial reconstruction", specialists.coverage())
