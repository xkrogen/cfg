#!/usr/bin/env python3
"""Unit tests for agent-nudge CLI utility (Codex ~/.codex backend + Herdr Antigravity backend)."""

import datetime
from importlib.machinery import SourceFileLoader
import importlib.util
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest import mock

SCRIPT_PATH = Path.home() / ".local/bin/agent-nudge"
loader = SourceFileLoader("agent_nudge", str(SCRIPT_PATH))
spec = importlib.util.spec_from_loader("agent_nudge", loader)
agent_nudge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agent_nudge)


class TestAgentNudgeHerdrAndShared(unittest.TestCase):
    def setUp(self):
        self.mock_agents = [
            {
                "pane_id": "w1:p6",
                "display_agent": "usps-setup",
                "agent": "codex",
                "agent_status": "working",
                "terminal_title_stripped": "usps-setup | usps",
                "agent_session": {"value": "01a16705-6d9a-7112-ae9f-52d65263134f"},
            },
            {
                "pane_id": "w1:p8",
                "display_agent": "usps-agy",
                "agent": "agy",
                "agent_status": "idle",
                "terminal_title_stripped": None,
                "agent_session": {"value": "3ef06365-8754-4186-b8bb-f35324537b4f"},
            },
        ]

    def test_resolve_target_exact_display_name(self):
        agent = agent_nudge.resolve_target("usps-setup", self.mock_agents)
        self.assertIsNotNone(agent)
        self.assertEqual(agent["pane_id"], "w1:p6")

    def test_resolve_target_exact_pane_id(self):
        agent = agent_nudge.resolve_target("w1:p8", self.mock_agents)
        self.assertIsNotNone(agent)
        self.assertEqual(agent["display_agent"], "usps-agy")

    def test_resolve_target_shorthand_pane_id(self):
        agent = agent_nudge.resolve_target("p6", self.mock_agents)
        self.assertIsNotNone(agent)
        self.assertEqual(agent["display_agent"], "usps-setup")

    def test_resolve_target_session_uuid(self):
        agent = agent_nudge.resolve_target(
            "01a16705-6d9a-7112-ae9f-52d65263134f", self.mock_agents
        )
        self.assertIsNotNone(agent)
        self.assertEqual(agent["display_agent"], "usps-setup")

    def test_resolve_target_case_insensitive_substring(self):
        agent = agent_nudge.resolve_target("agy", self.mock_agents)
        self.assertIsNotNone(agent)
        self.assertEqual(agent["display_agent"], "usps-agy")

    def test_parse_reset_datetime_full_date(self):
        text = "visit https://chatgpt.com/settings/usage to purchase more credits or try again at Oct 29th, 2026 3:17 AM."
        dt = agent_nudge.parse_reset_datetime(text)
        self.assertIsNotNone(dt)
        self.assertEqual(dt.year, 2026)
        self.assertEqual(dt.month, 10)
        self.assertEqual(dt.day, 29)
        self.assertEqual(dt.hour, 3)
        self.assertEqual(dt.minute, 17)

    def test_parse_reset_datetime_on_date(self):
        text = "⚠ 5h limit: 7% left · resets at 3:17 AM on 29 Oct · /status"
        dt = agent_nudge.parse_reset_datetime(text)
        self.assertIsNotNone(dt)
        self.assertEqual(dt.month, 10)
        self.assertEqual(dt.day, 29)
        self.assertEqual(dt.hour, 3)
        self.assertEqual(dt.minute, 17)

    def test_parse_reset_datetime_time_only(self):
        text = "resets at 4:30 PM · /status"
        dt = agent_nudge.parse_reset_datetime(text)
        self.assertIsNotNone(dt)
        self.assertEqual(dt.hour, 16)
        self.assertEqual(dt.minute, 30)

    def test_parse_reset_datetime_relative_duration(self):
        text = "Rate limit reached. Please try again in 15 minutes."
        before = datetime.datetime.now()
        dt = agent_nudge.parse_reset_datetime(text)
        after = datetime.datetime.now()
        self.assertIsNotNone(dt)
        self.assertTrue(
            before + datetime.timedelta(minutes=14, seconds=55)
            <= dt
            <= after + datetime.timedelta(minutes=15, seconds=5)
        )

    def test_parse_reset_datetime_relative_seconds(self):
        text = "Too Many Requests. Retry after 45s."
        before = datetime.datetime.now()
        dt = agent_nudge.parse_reset_datetime(text)
        after = datetime.datetime.now()
        self.assertIsNotNone(dt)
        self.assertTrue(
            before + datetime.timedelta(seconds=40)
            <= dt
            <= after + datetime.timedelta(seconds=50)
        )

    def test_parse_reset_datetime_iso(self):
        text = "Individual quota exceeded. Next window begins at 2026-10-30T05:00:00Z."
        dt = agent_nudge.parse_reset_datetime(text)
        self.assertIsNotNone(dt)
        self.assertEqual(dt.year, 2026)
        self.assertEqual(dt.month, 10)
        self.assertEqual(dt.day, 30)
        self.assertEqual(dt.hour, 5)
        self.assertEqual(dt.minute, 0)

    def test_inspect_session_agy_quota(self):
        sample_output = """
        • Generated implementation plan
        Quota: 0% left · auto · Gemini 3.8 Flash
        Error: individual quota reached. Please try again at Oct 30, 2026 4:15 AM
        """
        agent_meta = {
            "display_agent": "usps-agy",
            "agent": "agy",
            "agent_status": "idle",
        }
        with mock.patch.object(agent_nudge, "read_pane_output", return_value=sample_output):
            info = agent_nudge.inspect_session("w1:p8", agent_meta)
            self.assertEqual(info["quota_percent"], 0)
            self.assertEqual(info["agent_type"], "agy")
            self.assertTrue(info["has_limit_notice"])
            self.assertIn("Individual quota reached", info["limit_reason"])
            self.assertIsNotNone(info["reset_time"])
            self.assertEqual(info["reset_time"].hour, 4)
            self.assertEqual(info["reset_time"].minute, 15)

    def test_inspect_session_agy_capacity_exhausted(self):
        sample_output = """
        • Running tool
        MODEL_CAPACITY_EXHAUSTED: Model is overloaded. Please wait 10m before retrying.
        ? for shortcuts                                                  Quota: 100% · Gemini 3.8 Flash
        """
        agent_meta = {
            "display_agent": "usps-agy",
            "agent": "antigravity",
            "agent_status": "idle",
        }
        with mock.patch.object(agent_nudge, "read_pane_output", return_value=sample_output):
            info = agent_nudge.inspect_session("w1:p8", agent_meta)
            self.assertEqual(info["quota_percent"], 100)
            self.assertTrue(info["has_limit_notice"])
            self.assertIn("Model capacity exhausted", info["limit_reason"])
            self.assertIsNotNone(info["reset_time"])

    def test_inspect_session_agy_rate_limit_429(self):
        sample_output = """
        • Generating response
        HTTP 429 Too Many Requests: Rate limit exceeded.
        """
        agent_meta = {
            "display_agent": "usps-agy",
            "agent": "agy",
            "agent_status": "idle",
        }
        with mock.patch.object(agent_nudge, "read_pane_output", return_value=sample_output):
            info = agent_nudge.inspect_session("w1:p8", agent_meta)
            self.assertTrue(info["has_limit_notice"])
            self.assertTrue(info["is_currently_limited"])
            self.assertIn("Rate limit exceeded", info["limit_reason"])
            self.assertIn("429 Too Many Requests", info["limit_reason"])

    def test_inspect_session_agy_human_blocker(self):
        sample_output = "Accept this file edit? [y/N]: \n"
        agent_meta = {
            "display_agent": "usps-agy",
            "agent": "agy",
            "agent_status": "blocked",
        }
        with mock.patch.object(agent_nudge, "read_pane_output", return_value=sample_output):
            info = agent_nudge.inspect_session("w1:p8", agent_meta)
            self.assertTrue(info["is_waiting_human"])
            self.assertIn("file edit confirmation", info["human_reason"])

    def test_parse_reset_datetime_recent_time_does_not_assume_tomorrow(self):
        now = datetime.datetime.now()
        past_time = (now - datetime.timedelta(minutes=15)).strftime("%I:%M %p")
        text = f"■ You've hit your usage limit. Try again at {past_time}."
        dt = agent_nudge.parse_reset_datetime(text)
        self.assertIsNotNone(dt)
        self.assertTrue(dt <= now)
        self.assertEqual(dt.date(), now.date())

    def test_format_duration(self):
        self.assertEqual(agent_nudge.format_duration(45), "45s")
        self.assertEqual(agent_nudge.format_duration(125), "2m 05s")
        self.assertEqual(agent_nudge.format_duration(3665), "1h 01m 05s")


class TestCodexUnifiedBackend(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.codex_home = Path(self.tmp.name)
        (self.codex_home / "thread-writer-locks").mkdir()
        (self.codex_home / "sessions").mkdir()

        self.app_tid = "01a23555-b87a-7fa3-b5ea-f0dc3dfcb1b9"
        self.cli_tid = "01a16705-6d9a-7112-ae9f-52d65263134f"
        self.sub_tid = "01a23548-5c11-7340-9d6e-5aa0f75b2ce5"

        self.app_rollout = self.codex_home / "sessions" / f"rollout-{self.app_tid}.jsonl"
        self.app_rollout.write_text(
            "\n".join(
                [
                    json.dumps(
                        {
                            "type": "event_msg",
                            "payload": {
                                "type": "token_count",
                                "rate_limits": {
                                    "primary": {"used_percent": 20.0, "resets_at": 1890000000},
                                    "secondary": {"used_percent": 5.0, "resets_at": 1890500000},
                                    "rate_limit_reached_type": None,
                                },
                            },
                        }
                    ),
                    json.dumps({"type": "event_msg", "payload": {"type": "task_complete"}}),
                ]
            )
            + "\n",
            encoding="utf-8",
        )

        # Lock only app_tid as actively open
        (self.codex_home / "thread-writer-locks" / f"{self.app_tid}.lock").touch()
        (self.codex_home / "thread-writer-locks" / ".coordination.lock").touch()

        # session_index.jsonl
        (self.codex_home / "session_index.jsonl").write_text(
            json.dumps({"id": self.app_tid, "thread_name": "agent nudge test"}) + "\n",
            encoding="utf-8",
        )

        # state_6.sqlite (verify highest-version discovery works across schema bumps)
        con_s = sqlite3.connect(self.codex_home / "state_6.sqlite")
        con_s.execute(
            """CREATE TABLE threads (
                id TEXT PRIMARY KEY,
                name TEXT,
                title TEXT,
                cwd TEXT,
                source TEXT,
                originator TEXT,
                updated_at INTEGER,
                archived INTEGER DEFAULT 0,
                archived_at INTEGER,
                rollout_path TEXT
            )"""
        )
        con_s.executemany(
            "INSERT INTO threads VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    self.app_tid,
                    "agent nudge test",
                    "hi",
                    "/Users/xkrogen/dev/app",
                    "vscode",
                    "Codex Desktop",
                    2000,
                    0,
                    None,
                    str(self.app_rollout),
                ),
                (
                    self.cli_tid,
                    "usps-setup",
                    "setup usps",
                    "/Users/xkrogen/dev/usps",
                    "vscode",
                    "codex_named_sessions",
                    1900,
                    0,
                    None,
                    "",
                ),
                (
                    self.sub_tid,
                    "",
                    "subagent work",
                    "/Users/xkrogen/dev/app",
                    '{"subagent":{"thread_spawn":{"parent_thread_id":"01a23555"}}}',
                    "Codex Desktop",
                    2100,
                    0,
                    None,
                    "",
                ),
            ],
        )
        con_s.commit()
        con_s.close()

        # thread_history_1.sqlite
        con_h = sqlite3.connect(self.codex_home / "thread_history_1.sqlite")
        con_h.execute(
            """CREATE TABLE thread_turns (
                thread_id TEXT,
                turn_id TEXT,
                rollout_ordinal INTEGER,
                status TEXT,
                error_json TEXT,
                PRIMARY KEY (thread_id, turn_id)
            )"""
        )
        con_h.execute(
            "INSERT INTO thread_turns VALUES (?, ?, ?, ?, ?)",
            (self.app_tid, "turn-1", 1, "completed", None),
        )
        con_h.commit()
        con_h.close()

        # queue_1.sqlite
        con_q = sqlite3.connect(self.codex_home / "queue_1.sqlite")
        con_q.execute(
            "CREATE TABLE queued_items (id TEXT PRIMARY KEY, thread_id TEXT, payload_json TEXT)"
        )
        con_q.commit()
        con_q.close()

    def tearDown(self):
        self.tmp.cleanup()

    def test_list_codex_sessions_excludes_subagents_and_orders_loaded_first(self):
        sessions = agent_nudge.list_codex_sessions(self.codex_home)
        self.assertEqual([s["thread_id"] for s in sessions], [self.app_tid, self.cli_tid])
        self.assertTrue(sessions[0]["is_loaded"])
        self.assertEqual(sessions[0]["origin"], "app")
        self.assertFalse(sessions[1]["is_loaded"])
        self.assertEqual(sessions[1]["origin"], "cli")

    def test_resolve_unified_target_routes_codex_pane_to_codex_backend_and_agy_to_herdr(self):
        herdr_agents = [
            {
                "pane_id": "w1:p6",
                "display_agent": "usps-setup",
                "agent": "codex",
                "agent_status": "idle",
                "agent_session": {"value": self.cli_tid},
            },
            {
                "pane_id": "w1:p8",
                "display_agent": "usps-agy",
                "agent": "agy",
                "agent_status": "idle",
                "agent_session": {"value": "3ef06365-8754-4186-b8bb-f35324537b4f"},
            },
        ]
        # Even when queried by Herdr pane shorthand 'p6' or name 'usps-setup', Codex uses ~/.codex backend
        t_codex = agent_nudge.resolve_unified_target(
            "p6", codex_home=self.codex_home, herdr_all_agents=herdr_agents
        )
        self.assertIsNotNone(t_codex)
        self.assertEqual(t_codex["backend"], "codex")
        self.assertEqual(t_codex["thread_id"], self.cli_tid)

        t_app = agent_nudge.resolve_unified_target(
            "nudge test", codex_home=self.codex_home, herdr_all_agents=herdr_agents
        )
        self.assertIsNotNone(t_app)
        self.assertEqual(t_app["backend"], "codex")
        self.assertEqual(t_app["thread_id"], self.app_tid)

        # Antigravity continues to resolve to Herdr backend
        t_agy = agent_nudge.resolve_unified_target(
            "usps-agy", codex_home=self.codex_home, herdr_all_agents=herdr_agents
        )
        self.assertIsNotNone(t_agy)
        self.assertEqual(t_agy["backend"], "herdr")
        self.assertEqual(t_agy["herdr_agent"]["pane_id"], "w1:p8")

    def test_inspect_codex_session_active_limit_from_rpc(self):
        future_epoch = int((datetime.datetime.now() + datetime.timedelta(hours=2)).timestamp())
        mock_rpc = {
            "ordinaryUsageAllowed": False,
            "rateLimits": {
                "primary": {"usedPercent": 100, "resetsAt": future_epoch},
                "secondary": {"usedPercent": 42, "resetsAt": future_epoch + 86400},
                "rateLimitReachedType": "rate_limit_reached",
                "spendControlReached": False,
            },
        }
        session = agent_nudge.list_codex_sessions(self.codex_home)[0]
        with mock.patch.object(
            agent_nudge, "fetch_codex_account_rate_limits", return_value=mock_rpc
        ):
            info = agent_nudge.inspect_codex_session(session, codex_home=self.codex_home)
            self.assertTrue(info["is_currently_limited"])
            self.assertEqual(info["credit_percent"], 0)
            self.assertEqual(info["weekly_percent"], 58)
            self.assertEqual(
                info["reset_time"], datetime.datetime.fromtimestamp(future_epoch)
            )

    def test_inspect_codex_session_halted_turn_ready_for_recovery_nudge(self):
        con_h = sqlite3.connect(self.codex_home / "thread_history_1.sqlite")
        con_h.execute(
            "INSERT INTO thread_turns VALUES (?, ?, ?, ?, ?)",
            (
                self.app_tid,
                "turn-2",
                2,
                "failed",
                json.dumps(
                    {
                        "message": "You’ve hit your usage limit. Try again at Oct 23rd, 2026 2:07 AM.",
                        "codexErrorInfo": "usageLimitExceeded",
                    }
                ),
            ),
        )
        con_h.commit()
        con_h.close()

        mock_rpc = {
            "ordinaryUsageAllowed": True,
            "rateLimits": {
                "primary": {"usedPercent": 0, "resetsAt": 1890000000},
                "secondary": {"usedPercent": 15, "resetsAt": 1890500000},
                "rateLimitReachedType": None,
                "spendControlReached": False,
            },
        }
        session = agent_nudge.list_codex_sessions(self.codex_home)[0]
        with mock.patch.object(
            agent_nudge, "fetch_codex_account_rate_limits", return_value=mock_rpc
        ):
            info = agent_nudge.inspect_codex_session(session, codex_home=self.codex_home)
            self.assertFalse(info["is_currently_limited"])
            self.assertTrue(info["needs_recovery_nudge"])
            self.assertEqual(info["credit_percent"], 100)
            self.assertEqual(info["last_turn_id"], "turn-2")

    def test_send_codex_nudge_skips_when_queue_already_pending_and_passes_resume_when_unloaded(self):
        with mock.patch("subprocess.run") as mock_run:
            # Already has queued message -> no subprocess spawned
            ok = agent_nudge.send_codex_nudge(
                self.app_tid, "continue", is_loaded=True, queued_count=1, codex_home=self.codex_home
            )
            self.assertTrue(ok)
            mock_run.assert_not_called()

            # Unloaded thread -> passes --resume and verifies queue acknowledgment UUID
            q_uuid = "01a23556-e622-7433-9457-e68928e4f3f0"
            mock_run.return_value = mock.Mock(
                returncode=0,
                stdout=f"Queued message {q_uuid} for thread {self.cli_tid}.\n",
                stderr="",
            )
            ok2 = agent_nudge.send_codex_nudge(
                self.cli_tid, "continue", is_loaded=False, queued_count=0, codex_home=self.codex_home
            )
            self.assertTrue(ok2)
            called_cmd = mock_run.call_args[0][0]
            self.assertIn("queue", called_cmd)
            self.assertIn("--resume", called_cmd)
            self.assertIn(self.cli_tid, called_cmd)


if __name__ == "__main__":
    unittest.main()
