"""Offline tests for host dispatch and the boundary between discovery and model calls."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from studio import assignments, codex, routing


class CodexBridge(unittest.TestCase):
    def test_every_specialist_has_unique_model_pinned_fresh_launch(self):
        routes = routing.profiles()
        names = set()
        for role, (_, phase) in assignments.catalog().items():
            route = assignments.resolve(role, routes)
            launch = codex.spawn(
                Path("documentary one"),
                {
                    "role": role,
                    **route,
                    "task": role,
                    "instructions": "tasks/demo/instructions.md",
                    "folder": "tasks/demo",
                },
            )
            self.assertRegex(launch["task_name"], r"^[a-z0-9_]{1,64}$")
            self.assertNotIn(launch["task_name"], names)
            names.add(launch["task_name"])
            self.assertEqual(
                launch["model"], assignments.TERRA if phase == "worker" else assignments.ASTRA
            )
            self.assertEqual(launch["reasoning_effort"], route["effort"])
            self.assertEqual(launch["fork_turns"], "none")
            self.assertIn(role, launch["message"])
            self.assertIn(f"{codex.specialists.ROOT} as the working directory", launch["message"])
            self.assertIn(f"{sys.executable} -m studio", launch["message"])
            self.assertIn("documentary one/tasks/demo/job.json", launch["message"])
        self.assertEqual(len(names), 828)

    def test_unknown_or_mismatched_role_does_not_inherit(self):
        with self.assertRaisesRegex(ValueError, "Unknown specialist"):
            codex.probe("missing", routing.profiles())
        with self.assertRaisesRegex(ValueError, "Unexpected model"):
            codex.spawn(Path("."), {"role": "music_director", "model": assignments.TERRA})

    def test_host_surface_is_separate_from_injected_content(self):
        result = codex.surface(
            [
                {"type": "message", "role": "user", "content": [{"text": "t02_rack_focus_worker"}]},
                {
                    "type": "additional_tools",
                    "tools": [
                        {
                            "name": "collaboration",
                            "tools": [
                                {
                                    "name": "spawn_agent",
                                    "parameters": {"properties": {"model": {}, "task_name": {}}},
                                }
                            ],
                        }
                    ],
                },
            ]
        )
        self.assertEqual(
            result, {"spawn_fields": ["model", "task_name"], "technique_names_in_spawn_schema": 0}
        )

    def test_host_must_support_explicit_model_and_fresh_context(self):
        params = {"model": assignments.ASTRA, "fork_turns": "none"}
        fields = {"model": {"type": "string"}}
        tool = {"parameters": {"properties": fields, "required": ["model"]}}
        self.assertFalse(codex.compatible(params, tool))
        fields["fork_turns"] = {"type": "string", "enum": ["all"]}
        self.assertFalse(codex.compatible(params, tool))
        fields["fork_turns"]["enum"].append("none")
        self.assertTrue(codex.compatible(params, tool))
        tool["parameters"]["required"].append("agent_type")
        self.assertFalse(codex.compatible(params, tool))

    @patch("studio.codex.subprocess.run")
    def test_cli_must_load_the_role_in_developer_input(self, run):
        role = "t04_technical_diagrams_worker"

        def reply(command, **kwargs):
            self.assertEqual(command[:3], ["codex", "debug", "prompt-input"])
            self.assertIn('model="gpt-6.1-terra"', command)
            self.assertIn('model_reasoning_effort="medium"', command)
            body = json.loads(command[-2].removeprefix("developer_instructions="))
            self.assertIn("Technical diagrams", body)
            self.assertIn(role, body)
            return subprocess.CompletedProcess(
                command,
                0,
                stdout=json.dumps(
                    [
                        {"role": "developer", "content": [{"text": body}]},
                        {"role": "user", "content": [{"text": command[-1]}]},
                    ]
                ),
            )

        run.side_effect = reply
        self.assertEqual(codex.probe(role, routing.profiles()), assignments.TERRA)
        run.side_effect = None
        run.return_value.returncode = 0
        run.return_value.stdout = "[]"
        with self.assertRaisesRegex(ValueError, "developer input"):
            codex.probe(role, routing.profiles())
