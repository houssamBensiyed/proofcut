import tempfile
import unittest
from pathlib import Path
from studio import assignments, delegation


class Batch(unittest.TestCase):
    def test_explicit_membership_and_context(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "workflow").mkdir()
            a, b, c, d = labels = ["frame_2d_planner_" + str(i)*12 for i in range(4)]
            ctx = "/root/" + a
            for label in labels:
                delegation.append(root, "ready", role="story_editor" if label == c else
                                  "frame_2d_planner", model=assignments.ASTRA,
                                  task_name=label, task=label, name=label)
            with self.assertRaises(ValueError):
                delegation.launched(root, b, ctx, "task_name", a)
            delegation.launched(root, a, ctx, "task_name")
            for label, leader in [(c, a), (b, None), (b, "unknown")]:
                with self.assertRaises(ValueError):
                    delegation.launched(root, label, ctx, "task_name", leader)
            delegation.launched(root, b, ctx, "task_name", a)
            with self.assertRaises(ValueError):
                delegation.launched(root, d, ctx, "task_name", b)
            delegation.append(root, "completed", task_name=a, context=ctx, receipt="done")
            answer = {"agent":{"context":ctx,"context_source":"task_name"}}
            self.assertEqual(delegation.submission_label(root, b, answer), a)
            with self.assertRaises(ValueError):
                delegation.submission_label(root, b, {"agent":{"context":"/other/"+a}})
