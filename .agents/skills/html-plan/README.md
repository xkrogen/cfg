# html-plan

Get a plan you can read in a minute and answer in place.

This is a locally vendored copy of the upstream `html-plan` skill (v1.0.0, by Thariq Shihipar,
from [anthropics/claude-plugins-community](https://github.com/anthropics/claude-plugins-community)).
It is pinned to one upstream commit and tracked in the personal `cfg` repo. Pinning, local
modifications, and refresh steps are in [PROVENANCE.md](PROVENANCE.md).

```
/html-plan add send later to the composer
```

Produces one HTML page. The plan is a tree of claims:

| Level | Answers | Shown as |
|---|---|---|
| Title | What is this? | a short name, with the user's own words under "Why" |
| 1 | What can someone now do or see? | a UI mockup or a state machine |
| 2 | How does that work? | a call stack, a schema or a snippet |
| 3 | Where? | the code |

Closed, the tree is the summary. Open it one level at a time. Each decision has a number, and a
button at the bottom ("3 to answer") goes to the next one you have not opened. Pick options, edit
a schema, comment on any claim or line, then press **Respond** and paste the one response back to
your agent.

## Requirements

- Node.js, to pack the page into a single file with `runtime/pack.mjs`. No npm dependencies.
- A browser, to open the page.

```bash
node ~/.agents/skills/html-plan/runtime/pack.mjs plan.html --root <repo>   # lint + pack → plan.packed.html
node ~/.agents/skills/html-plan/runtime/pack.mjs plan.html --lint-only     # lint only
```

See `examples/scheduled-send.html` for a full plan, and `references/blocks.md` for block syntax.

## License

Apache-2.0 (see [LICENSE](LICENSE)), copied verbatim from upstream. Upstream `plugin.json` says
MIT, and the mismatch is tracked upstream. See [PROVENANCE.md](PROVENANCE.md#license-notes).
