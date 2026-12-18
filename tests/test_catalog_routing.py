"""Validate catalog metadata, lookup scope and offline recovery without contacting upstream."""

import hashlib
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from studio import library


class Coverage(unittest.TestCase):
    def test_three_levels_and_counts(self):
        counts = library.check()
        self.assertEqual(sum(counts.values()), 13072)
        self.assertGreater(counts["unreviewed"], 0)
        self.assertEqual([len(x) for x in library.lookup().values()], [20, 25, 15, 8, 8])
        self.assertEqual(sum(len(s["files"]) for s in library.SOURCES.values()), 1063)

    def test_explainer_ids_resolve_different_originals(self):
        a, b = (library.lookup(k) for k in ("K00", "K33"))
        self.assertEqual(a["name"], b["name"])
        for k in ("id", "sha256", "source", "commit", "root"):
            self.assertNotEqual(a[k], b[k])

    def test_bidirectional_lookup_has_no_implicit_reads(self):
        with patch.object(library, "guide", side_effect=AssertionError("Unexpected guide read")):
            for code in library.INDEX["techniques"]:
                for key, link in library.lookup(code)["resources"].items():
                    back = library.lookup(key)["techniques"][code]
                    self.assertEqual(back["scope"], link["scope"])
                    self.assertTrue(back["reason"])

    def test_all_styles_and_technical_candidates(self):
        rows = list(library.ledger())
        self.assertEqual(len({(x["technique"], x["resource"]) for x in rows}), 13072)
        self.assertEqual(
            len(
                {
                    x["resource"]
                    for x in rows
                    if x["resource"].isdecimal() and x["status"] != "unreviewed"
                }
            ),
            132,
        )
        self.assertEqual(
            sum(x.get("candidate") == "technical" and x["resource"] == "K04" for x in rows), 31
        )
        self.assertIn("spline", library.lookup("A07")["resources"]["K05"]["reason"])
        self.assertEqual(library.lookup("M02")["resources"]["041"]["scope"], "method")

    def test_clean_hold_can_have_no_resources(self):
        self.assertEqual(library.lookup("F08")["resources"], {})
        self.assertEqual(library.lookup("S02")["resources"], {})
        self.assertEqual(library.lookup("K26")["scope"], "delivery")
        self.assertIn("K15", library.lookup("S02")["exclusions"])
        self.assertEqual(library.association("S02", "K15")["scope"], "incompatible")
        self.assertEqual(library.association("S02", "K26"), {"status": "unreviewed"})

    def test_candidate_reviews_and_conditional_specialties(self):
        candidates = [row for row in library.ledger() if "candidate" in row]
        self.assertEqual(len(candidates), 54)
        self.assertTrue(all(row["status"] == "reviewed" and row["reason"] for row in candidates))
        for key in ("K17", "K26", "K37"):
            self.assertFalse(library.lookup(key)["techniques"])
        for key in ("K19", "K21", "K25", "K28", "K38", "K39"):
            self.assertTrue(0 < len(library.lookup(key)["techniques"]) < 5)

    def test_missing_and_corrupt_cache(self):
        with (
            tempfile.TemporaryDirectory() as scratch,
            patch.object(library, "CACHE", Path(scratch)),
        ):
            item = library.resource("046")
            with self.assertRaisesRegex(ValueError, "Missing"):
                library.guide("046")
            path = Path(scratch) / item["commit"] / item["path"]
            path.parent.mkdir(parents=True)
            path.write_text("Different revision")
            with self.assertRaisesRegex(ValueError, "Changed guide"):
                library.guide("046")

    def test_pinned_tree_cold_fetch_warm_reuse_and_missing_reference(self):
        repo = "fixture/skills"
        with tempfile.TemporaryDirectory() as scratch:
            folder = Path(scratch)
            upstream = folder / "upstream"
            cache = folder / "cache"
            subprocess.run(["git", "init", "-q", upstream], check=True)

            def git(*args):
                return subprocess.check_output(["git", "-C", upstream, *args], text=True).strip()

            (upstream / "SKILL.md").write_text("[reference](guide.md)")
            (upstream / "guide.md").write_text("fixture")
            git("add", ".")
            git("-c", "user.name=test", "-c", "user.email=test@example.org", "commit", "-qm", "one")
            files = {
                k: hashlib.sha256((upstream / k).read_bytes()).hexdigest()
                for k in ("SKILL.md", "guide.md")
            }
            source = {"commit": git("rev-parse", "HEAD"), "files": files}
            (upstream / "guide.md").write_text("later upstream")
            git(
                "-c", "user.name=test", "-c", "user.email=test@example.org", "commit", "-qam", "two"
            )
            with (
                patch.dict(library.SOURCES, {repo: source}),
                patch.dict(
                    "os.environ",
                    {
                        "GIT_CONFIG_COUNT": "1",
                        "GIT_CONFIG_KEY_0": "url." + upstream.as_uri() + ".insteadOf",
                        "GIT_CONFIG_VALUE_0": "https://github.com/fixture/skills.git",
                    },
                ),
            ):
                library.acquire(repo, cache)
                with patch("subprocess.run", side_effect=AssertionError("Unexpected network")):
                    library.acquire(repo, cache)
                directory = cache / source["commit"]
                self.assertEqual((directory / "guide.md").read_text(), "fixture")
                (directory / "guide.md").rename(folder / "old")
                with self.assertRaisesRegex(ValueError, "inventory"):
                    library.verify(repo, cache)
                del files["guide.md"]
                with self.assertRaisesRegex(ValueError, "Unresolved reference"):
                    library.verify(repo, cache)
