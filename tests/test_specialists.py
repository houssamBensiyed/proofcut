import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

from studio import recipes, specialists


class SpecialistCatalogTests(unittest.TestCase):
    def test_all_profiles(self):
        names = set()
        paths = set()
        for key, recipe in recipes.BOOK.items():
            for phase in specialists.PHASES:
                with self.subTest(key=key, phase=phase):
                    name = specialists.role(key, phase)
                    self.assertRegex(name, rf"^t{key[0].lower()}_[a-z0-9_]+_{phase}$")
                    self.assertNotIn(name, names)
                    names.add(name)
                    relative = specialists.path(key, phase)
                    self.assertNotIn(relative, paths)
                    paths.add(relative)
                    with (specialists.ROOT / relative).open("rb") as stream:
                        actual = tomllib.load(stream)
                    self.assertEqual(actual, specialists.profile(key, phase))
                    self.assertEqual(actual["name"], name)
                    self.assertEqual(
                        actual["model"], "gpt-6.1-terra" if phase == "worker" else "gpt-6.3-astra"
                    )
                    self.assertEqual(actual["model_reasoning_effort"], "medium")
                    instructions = actual["developer_instructions"]
                    if phase == "planner":
                        for required in (
                            "generate",
                            "edit",
                            "reuse",
                            "native",
                            "source",
                            "art_request",
                        ):
                            self.assertIn(required, instructions)
                    for group, leaves in recipe["dependencies"].items():
                        self.assertIn(group, instructions)
                        for leaf in leaves:
                            self.assertIn(leaf, instructions)
                    for step in recipe["steps"]:
                        self.assertIn(step, instructions)
                    self.assertIn(recipe["check"], instructions)
                    self.assertIn(recipe["repair"], instructions)
                    self.assertEqual(
                        specialists.route(key, phase),
                        {"model": actual["model"], "effort": "medium", "profile": relative},
                    )
        self.assertEqual(len(names), len(recipes.BOOK) * 3)
        self.assertEqual(
            paths,
            {
                str(p.relative_to(specialists.ROOT))
                for p in (specialists.ROOT / ".codex/agents/techniques").rglob("*.toml")
            },
        )

    def test_repository_and_codex_guidance(self):
        for path in ("AGENTS.md", ".codex/AGENTS.md"):
            text = (specialists.ROOT / path).read_text()
            for phrase in (
                "276",
                "Astra 6.3",
                "Terra 6.1",
                "scene.plan",
                "plan_receipt",
                "visual_parts",
                "art_request",
                "clarify",
                "synchronized",
                "OpenGameArt.org",
            ):
                self.assertIn(phrase, text)

    def test_missing_and_invalid_do_not_fallback(self):
        key = next(iter(recipes.BOOK))
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(specialists, "ROOT", Path(directory)),
        ):
            with self.assertRaises(ValueError):
                specialists.route(key, "worker")
            file = Path(directory) / specialists.path(key, "worker")
            file.parent.mkdir(parents=True)
            file.write_text('model = "wrong"\n')
            with self.assertRaises(ValueError):
                specialists.route(key, "worker")
        with self.assertRaises(ValueError):
            specialists.role(key, "unknown")
        with self.assertRaises(ValueError):
            specialists.role(("unknown", "unknown"), "worker")


if __name__ == "__main__":
    unittest.main()
