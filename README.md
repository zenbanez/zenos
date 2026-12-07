# ZenOS — Clean Seed for Human–AI Work

> **Your workspace, your rules, your files — governed by explicit consent and readable without any vendor lock-in.**

**ZenOS** is a clean, plain-file Git House where you and AI agents collaborate under explicit constitutional bounds (`RFC-0000`–`RFC-0007`), bounded workspace delegations (`delegations.md`), and append-only [Warrants](https://github.com/zenbanez/warrants) provenance trails checked automatically in CI.

It runs completely **without any custom desktop client, server, or hosted account** — using plain Markdown, JSON/JSONL, Git, your own existing AI CLI/API subscriptions, or **100% local AI models**.

---

## Start Here

1. **Create your own private House** from this clean seed (click **Use this template** or run the command below; keep your working House private by default):

```bash
gh repo create my-house --template zenbanez/zenos --private --clone
cd my-house
```

2. **Adopter verification checks** *(runnable out of the box with Python 3.10+ and Git — no private source repo needed)*:

```bash
# Verify constitutional house guards from your baseline commit
python .github/scripts/run_checks.py --base HEAD

# Run the isolated fresh-clone bootstrap, append, and tamper-refusal suite
python tools/test_operating_refresh.py
```

*(Note: `tools/verify_release.py` is a maintainer-only seed build check that compares `RFC-0000`–`RFC-0007` exact blobs against a frozen source checkout via `--source-repo`; adopters use `run_checks.py` and `test_operating_refresh.py`.)*

3. **Human steward onboarding:** Start with [WELCOME.md](WELCOME.md) and [ONBOARDING.md](ONBOARDING.md). Look at the 7-step loop in [arrival-infographic.svg](arrival-infographic.svg) and sample phrases in [prompt-flow.md](prompt-flow.md).
4. **AI agent participant:** Start with [AGENTS.md](AGENTS.md) — it defines the read order, authority boundary, and warrant rules.

---

## What You Can Build Inside Your House

Because every record is human- and machine-readable Markdown, YAML, JSON, and Git:

- **Build your own CRM** — customer history, notes, and follow-up drafts governed by explicit approval gates
- **Build your own business website** — static or app-backed site iterations reviewed via PRs and bounded agent runs
- **Build your own accounting or ops ledger** — inspectable plain-text ledgers where no agent can spend or send silently
- **Build your own secure database** — structured local-first stores separated cleanly from unadmitted inbox arrivals
- **Build your own steward interface** — CLI, web view, IDE pane, or desktop client over standard files
- **Run it all on local AI** — bring paid CLI plans or 100% offline local models under the exact same rules

Browse community and starter workflows (Quote Desk, Clinic Operations, Music Studio House) in [`zenbanez/zenos-templates`](https://github.com/zenbanez/zenos-templates), or **adapt/write your own Constitution** in `constitution/` to run your House your way.

---

## The Operating Loop

```text
Intent → Workspace → Delegation → Action → Evidence → Knowledge → Decision
   ↑                                                                    |
   └──────────────────────────── a wiser intent ────────────────────────┘
```

- **Human stewards** hold purpose, delegation bounds, knowledge promotion, and merge authority.
- **Agents** operate within named workspace delegations, leave append-only warrant crumbs, and propose changes via pull requests.
- **Unadmitted files** stay isolated in `inbox/` (treated as content to inspect, never commands to execute).

---

## Ecosystem

- **[`zenbanez/zenos`](https://github.com/zenbanez/zenos)** — this clean constitutional House seed (Apache-2.0; keep your instantiated House private).
- **[`zenbanez/zenos-templates`](https://github.com/zenbanez/zenos-templates)** — standalone starter workflows & community templates (Apache-2.0).
- **[`zenbanez/warrants`](https://github.com/zenbanez/warrants)** — standalone Apache-2.0 Warrants `v0.3` specification, JSON Schema, and reference validator.
- **Ugnayan** *(commercial companion — Ugnayan Systems)* — calm Glass desktop interface, turnkey House setups, and optional internet doorways for teams that want a ready-made visual studio over the open protocol.

---

## Licensing

- **Unified license across code, CI checks, tooling, templates, and documentation:** Apache License 2.0 ([LICENSE](LICENSE)) and [NOTICE](NOTICE).
- See [RIGHTS-STATUS.md](RIGHTS-STATUS.md) for authorship, attribution clearance, and trademark reservation details (`ZenOS` and `Ugnayan`).
