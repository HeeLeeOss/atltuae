# Coverage ledger: Made-up example, not a research result

Cycle 1, generated 2026-01-31T12:00:00Z.

This is a map of what has and has not been covered. It is not a final answer.

**This cycle was cut short by a budget cap:** stopped at the source cap; swimming safety was not reached

| | Count |
|---|---|
| Covered | 1 of 3 |
| Partly covered | 1 of 3 |
| Missing | 1 of 3 |
| Open on the frontier | 2 |

A node counts as covered only if depth × verification × independence is at least 0.6.

## Frontier: what is still open

- **Why do the two record series disagree?** (`records-disagree`)
  - More depth, at `tides.records`
  - Provenance: claim `sha256:eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee`
- **Which open sources cover tides and swimming safety?** (`swimming-open`)
  - New ground, at `tides.swimming`
  - Provenance: document docs/example-taxonomy.md

## Missing (1)

- **Tides and swimming safety** (`tides.swimming`)
  - Under: `tides`
  - **High stakes (safety):** informational, not advice; needs review by a credentialed expert
  - Why it is not covered: not-attempted
  - Worked on this cycle: no
  - Provenance: document docs/example-taxonomy.md

## Partly covered (1)

- **Historic tide records** (`tides.records`)
  - Under: `tides`
  - Why it is not covered: conflicting-sources
  - Worked on this cycle: yes
  - Claims: 0 verified, 1 unverified, 1 contradicted; sources: 2
  - Quality: 0.1 (depth 0.5 × verification 0.4 × independence 0.5)
  - Provenance: claim `sha256:dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd`; claim `sha256:eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee`

## Covered (1)

- **Tides** (`tides`)
  - Worked on this cycle: yes
  - Claims: 2 verified, 0 unverified, 0 contradicted; sources: 3
  - Quality: 0.72 (depth 0.9 × verification 1 × independence 0.8)
  - Not covered below it: `tides.records`, `tides.swimming`
  - Provenance: claim `sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`; claim `sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb`; source `sha256:cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc`

## About this ledger

The references above were **not** checked against a provenance store.

Licence: CC-BY-4.0.
