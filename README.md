# spore-evolution

This repository records Spore Enhancement Proposals (SEPs) and the decisions
made about them. The [Spore roadmap](ROADMAP.md) covers the proof kernel,
developer tools and compiler self-hosting. It also describes how to assess
Spore for automation, formal mathematics and native applications.

- Read the [design vision](VISION.md) for the project's original goals.
- Consult the [language specification](https://github.com/spore-lang/spore-spec) for language rules and conformance cases.
- See the [compiler repository](https://github.com/spore-lang/spore) for installation, supported features and examples.

The current Spec relation target uses `impl A <: B;` and checked completion bodies. See the [2026-11-15 synchronization note](docs/decisions/2026-11-15-impl-relations.md) for ownership requirements and implementation boundaries; historical SEP status is unchanged.

## SEP status

- **Accepted** — [SEP-0000, Spore Enhancement Proposal Process](seps/SEP-0000-process.md)
- **Draft** — [Script Mode & Inline Script Metadata](drafts/script-mode.md)

The [proposal index](seps-index.json) includes both numbered SEPs and
unnumbered drafts. Acceptance records a design decision. Implementation
and release can follow later.

## Repository layout

- `drafts/` - unnumbered proposal drafts under active discussion
- `seps/` - numbered SEP documents and historical process records
- `templates/` - authoring templates for new proposals
- `schemas/` - machine-readable rules for SEP metadata and shared contracts
- `scripts/` - repository validation and automation helpers

## Authoring

For agent-assisted SEP drafting, revision, or review, use the repository
[spore-add-proposal skill](.agents/skills/spore-add-proposal/SKILL.md).
It applies the existing process and local checks; no global skill installation
is required.

Read [SEP-0000](seps/SEP-0000-process.md) and the [process glossary](GLOSSARY.md)
before choosing a template for a new proposal.

- [Standards Track](templates/standards-track.md)
- [Process](templates/process.md)
- [Informational](templates/informational.md)

## Validation

Run the repository checks before opening a PR:

```bash
uv run scripts/validate_sep_documents.py
uv run scripts/check_sep_index.py
uv run scripts/check_terminology_consistency.py
```

If SEP metadata changed, regenerate the committed index first:

```bash
uv run scripts/check_sep_index.py --fix
```
