import tempfile
import unittest
from pathlib import Path

from project_fixture import write_project
from studio.plan import read, save
from studio.screen import screen


class Screen(unittest.TestCase):
    def test_local_movie_and_escaped_script_without_decision(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            write_project(root)
            (root / "out").mkdir(exist_ok=True)
            data = read(root, "film")
            data["sections"][0]["text"] = "<script>BAD()</script>"
            save(root / "film.json", data)
            movie = root / "out/First #1.mp4"
            movie.touch()
            page = screen(root, movie.name).read_text()
            self.assertIn("First%20%231.mp4", page)
            self.assertIn("&lt;script&gt;BAD()", page)
            self.assertEqual(page.count("<button data-at="), len(data["sections"]))
            self.assertFalse((root / "reviews/current.json").exists())
            for name in ["../secret.mp4", "wrong.txt", "absent.mp4"]:
                with self.assertRaises(ValueError):
                    screen(root, name)
