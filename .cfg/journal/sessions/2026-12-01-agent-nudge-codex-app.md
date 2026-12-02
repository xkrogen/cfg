# Unify agent-nudge Codex support across Codex App and CLI via ~/.codex

## Outcome

- Updated `~/.local/bin/agent-nudge` to handle all Codex sessions (Codex Desktop app and Codex CLI) directly through `~/.codex/` state instead of Herdr terminal scraping, while retaining Herdr pane inspection and `herdr agent prompt` for Antigravity (`agy`) sessions:
  - **Discovery & resolution**: Queries the latest `state_*.sqlite` (`threads`), `session_index.jsonl`, and `thread-writer-locks/*.lock` (bridging Herdr `codex` pane IDs to their `~/.codex` thread UUIDs if referenced by pane ID).
  - **Limit & turn state**: Reads `thread_history_*.sqlite` (`thread_turns` status and `codexErrorInfo` such as `usageLimitExceeded`), rollout JSONL tails, and live server-side quota via short-lived `codex app-server --listen stdio://` `account/rateLimits/read` RPC (`ordinaryUsageAllowed`, `usedPercent`, and exact epoch `resetsAt`).
  - **Wakeup delivery**: Uses `codex queue --thread <UUID> --message <TEXT>` (adding `--resume` when unloaded) and checks `queue_*.sqlite` (`queued_items`) to avoid duplicate queueing. Wakes live Codex Desktop and CLI sessions without stealing focus, modifying unsent drafts, or requiring an unlocked screen.
- Verified with 22 passing unit tests in `~/.cfg/tests/test_agent_nudge.py`, live `account/rateLimits/read` RPC inspection, `--list` / `-1` checks, and an end-to-end live wakeup turn on the `agent nudge test` thread (`01a23555-b87a-7fa3-b5ea-f0dc3dfcb1b9`) in the running Codex Desktop app.
