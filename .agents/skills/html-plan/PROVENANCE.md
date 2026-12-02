# PROVENANCE — html-plan

This directory is a **one-time, pinned vendored copy** of an upstream skill. It is not
updated automatically. Refresh it deliberately with the steps in [Refreshing](#refreshing).

## Upstream

| Field | Value |
|---|---|
| Repository | https://github.com/anthropics/claude-plugins-community |
| Subdirectory | `html-plan/` (skill at `html-plan/skills/html-plan/`) |
| Plugin name / version | `html-plan` / `1.0.0` (`html-plan/.claude-plugin/plugin.json`) |
| Author | Thariq Shihipar (`author.name` in `plugin.json`) |
| Upstream license (root) | Apache-2.0 (`LICENSE` at repo root) |
| Upstream license (plugin.json) | `"license": "MIT"`; no license file nested under `html-plan/` |

## Pins

| Item | Value |
|---|---|
| **Pinned `html-plan/` commit** | `88003be1129c09381d27100b37a8fdc21b3214bf` (2026-10-05T19:46:48Z, "html-plan: calmer page style") |
| `html-plan/` tree SHA at pin | `9f86888caf8fa66c6bf65ccdd7724e9dfc61fea9` |
| Repo `main` HEAD checked | `456db8779f3333f235c86169cc40b45457407a87` (2026-12-01T21:42:00Z) |
| `html-plan/` tree SHA at `main` HEAD | `9f86888caf8fa66c6bf65ccdd7724e9dfc61fea9` (identical, so no `html-plan/` changes since the pin) |
| Sync date | 2026-12-02 |

The `html-plan/` tree SHA is identical at the pin and at `main` HEAD, so the pinned contents
equal the contents at `main` HEAD on 2026-12-01.

## License notes

- The root `LICENSE` (Apache-2.0, 11358 bytes) is copied verbatim to `LICENSE` here. Keep it
  unchanged.
- `html-plan/.claude-plugin/plugin.json` declares `MIT`, and there is no nested license file.
  This mismatch is tracked upstream in `anthropics/claude-plugins-community#2403`, which was
  open at sync time.
- Erik accepted either permissive license for personal, local use of this skill.
- Apache-2.0 Section 4(b) requires notice of modifications. Every local change is listed in
  [Local modifications](#local-modifications).

## File mapping

Blob SHAs are Git object IDs (`git hash-object <file>`). Locally, the verbatim files
match upstream blob for blob.

| Local path | Upstream path | Status | Upstream blob SHA | Local blob SHA |
|---|---|---|---|---|
| `SKILL.md` | `html-plan/skills/html-plan/SKILL.md` | **modified** (see below) | `140f8756f752f2abf718307f0fad2cd2dc715463` | `52e0e30e8eb38205ea9f0d4f4784508713a8ab06` |
| `references/blocks.md` | `html-plan/skills/html-plan/references/blocks.md` | verbatim | `65f514b3af56fe1195e9cd95bb5ac8adc9b58250` | `65f514b3af56fe1195e9cd95bb5ac8adc9b58250` |
| `examples/scheduled-send.html` | `html-plan/skills/html-plan/examples/scheduled-send.html` | verbatim | `b05fddaa0f13b512c519cc9d2891cc8eb67011e3` | `b05fddaa0f13b512c519cc9d2891cc8eb67011e3` |
| `runtime/htmlplan.css` | `html-plan/skills/html-plan/runtime/htmlplan.css` | verbatim | `c2414ee57a3210cee237336d9ddf9344789bd5bd` | `c2414ee57a3210cee237336d9ddf9344789bd5bd` |
| `runtime/htmlplan.js` | `html-plan/skills/html-plan/runtime/htmlplan.js` | verbatim | `e8696b30c123e8cedae8d874c78cd07fa2537b1c` | `e8696b30c123e8cedae8d874c78cd07fa2537b1c` |
| `runtime/pack.mjs` | `html-plan/skills/html-plan/runtime/pack.mjs` | verbatim | `710a96c43747139bb1c85f46eccea05b61c6c9ec` | `710a96c43747139bb1c85f46eccea05b61c6c9ec` |
| `LICENSE` | `LICENSE` (repo root) | verbatim | `d645695673349e3947e8e5ae42332d0ac3164cd7` | `d645695673349e3947e8e5ae42332d0ac3164cd7` |
| `README.md` | `html-plan/README.md` | **adapted** (local README, not a copy) | `2bd9c37d6470566954e90ad93c26fa4c0e042f50` | n/a |
| `PROVENANCE.md` | none (local) | local-only | n/a | n/a |

Upstream `html-plan/.claude-plugin/plugin.json` (blob `16544b2d99db5904e89461674c9993a58c23be18`)
is not vendored. Its metadata is recorded in [Upstream](#upstream).

## Local modifications

Only `SKILL.md` and `README.md` differ from upstream. The runtime, references, example, and
license files are byte-identical to upstream.

`SKILL.md`:

1. **Added a provenance blockquote** under the `# html-plan` heading that points to this file.
2. **Replaced the Claude Code argument placeholder** `Plan this: $ARGUMENTS` with
   `Plan this: the change the user asked for after /html-plan, or the change they named in the conversation.`
   `$ARGUMENTS` is substituted only by Claude Code, so other agents would receive the literal text.

Nothing else changed. The frontmatter (`name`, `description`) is unchanged and is valid for
Copilot CLI, Codex, and Claude Code.

`README.md` is a local rewrite of upstream `html-plan/README.md`. It keeps the same
credit and license information and adds the local-copy notice and Node requirement.

Known Claude-specific strings were left intentionally, because they are user-visible UI copy
in `runtime/htmlplan.js` and `runtime/htmlplan.css` and this copy stays verbatim for clean
diffs. They are "Copy response" and "Paste into Claude" (`htmlplan.js`), "Comment for Claude…",
"Copied — paste it back to Claude", "This goes to Claude when you press Send.", and CSS font
names ("Anthropic Sans/Serif/Mono", which fall back to system fonts). Expect these strings to
remain until upstream changes them.

## Safety review (pack.mjs and htmlplan.js, at sync time)

- `pack.mjs` makes no network calls and does not use `eval` or `new Function`.
- `pack.mjs` runs only `git rev-parse` and `git cat-file` (`execFileSync`, no shell). It never
  runs `status`, `diff`, or `show`, which can start external programs.
- `pack.mjs` reads files only inside the `--root`, the page's folder, or the runtime folder. It
  refuses secret-looking file names and writes only the `-o` path (default: next to the input,
  `*.packed.html`) and `*.artifact.html` when `--artifact` is given.
- `htmlplan.js` makes no network calls. It uses `localStorage` for the reader's own answers and
  `navigator.clipboard` for "Copy response".
- Any refresh must repeat this review on the new `pack.mjs` and `htmlplan.js`.

## Refreshing

Run these from any directory. Use `gh-oss` for every GitHub CLI call (see the `oss` skill).
Do not write scratch files under `/tmp`.

```bash
G="$HOME/.agents/skills/oss/scripts/gh-oss"
R=anthropics/claude-plugins-community
PIN=88003be1129c09381d27100b37a8fdc21b3214bf

# 1. Current main HEAD and the html-plan/ tree SHA. If the tree SHA equals
#    9f86888caf8fa66c6bf65ccdd7724e9dfc61fea9, nothing under html-plan/ changed.
"$G" api "repos/$R/commits/main" --jq '.sha + " " + .commit.committer.date'
"$G" api "repos/$R/git/trees/main" --jq '.tree[] | select(.path=="html-plan") | .sha'

# 2. Commits touching html-plan/ on main since the pin (the pin itself is listed).
"$G" api --paginate "repos/$R/commits?sha=main&path=html-plan" \
  --jq '.[] | "\(.sha[0:12]) \(.commit.committer.date) \(.commit.message | split("\n")[0])"'

# 3. Files under html-plan/ that differ between the pin and main.
"$G" api "repos/$R/compare/$PIN...main" \
  --jq '.files[] | select(.filename | startswith("html-plan/")) | "\(.status) \(.filename)"'
```

To inspect a changed file, fetch it at the new commit into a scratch directory under the
working tree, then diff it against this copy. Replace `NEW_SHA` and the path as needed:

```bash
"$G" api -H "Accept: application/vnd.github.raw" \
  "repos/$R/contents/html-plan/skills/html-plan/runtime/htmlplan.js?ref=NEW_SHA" > scratch-htmlplan.js
git diff --no-index --stat ~/.agents/skills/html-plan/runtime/htmlplan.js scratch-htmlplan.js
```

Then:

1. Take the upstream diff for each file. Apply only the changes that matter, keep the
   verbatim-file blobs unchanged where possible, and reapply the two `SKILL.md` local edits
   listed under [Local modifications](#local-modifications).
2. Repeat the [Safety review](#safety-review-packmjs-and-htmlplanjs-at-sync-time) on any changed
   `pack.mjs` or `htmlplan.js`.
3. Update the **Pins**, **File mapping** blob SHAs (`git hash-object`), and the
   **Upstream** version if `plugin.json` changed.
4. Validate: `node --check runtime/pack.mjs`, `node --check runtime/htmlplan.js`, then
   `node runtime/pack.mjs examples/scheduled-send.html --lint-only`.
5. Delete the scratch file, then commit in the personal `cfg` repo.

Keep this file current. Describe the state as it is now, not how it changed.
