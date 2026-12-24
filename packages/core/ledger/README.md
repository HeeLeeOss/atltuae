# Coverage ledger

One snapshot per cycle of what the engine has covered, partly covered and not covered, with a list
of what is still open. `example.md` shows a rendered page; its content is made up.

```ts
import { publishLedger } from "@atltuae/core/ledger";
import { writeFile } from "node:fs/promises";

// "wx" refuses to replace a cycle that is already published.
await publishLedger(ledger, (name, text) => writeFile(`${dir}/${name}`, text, { flag: "wx" }));
```

This writes `cycle-0001.json` (the data) and `cycle-0001.md` (the page). `parseLedger` only
validates and `renderLedger` only returns the page. All three refuse an invalid ledger and list
every problem found. The cycle orchestrator (`atltuae-loop-006`) is to call `publishLedger`; it is
not built yet, so nothing publishes a ledger today.

## Format

The types are in `schema.ts`. Every field is required, and unknown fields are refused.

| Ledger field | Meaning |
|---|---|
| `schemaVersion` | `1` |
| `domain`, `cycle`, `generatedAt` | What was mapped, the cycle number from 1, and the UTC time |
| `truncated` | The truncation note if a budget cap stopped the cycle, otherwise `null` |
| `qualityFloor` | Above 0, at most 1. Governance sets it, so there is no default |
| `nodes` | The taxonomy, a tree or DAG |
| `frontier` | What is open: `id`, `nodeId`, `kind` (`breadth` or `depth`), `question`, `provenance` |
| `exhaustion` | `null`, or `provedBy` and `provenance` |

| Node field | Meaning |
|---|---|
| `id`, `title`, `parents` | Identity and place in the taxonomy |
| `status` | `covered`, `partial` or `missing` |
| `attempted` | Whether this cycle worked on the node |
| `gapReason` | Why it is not covered; `null` only for a covered node |
| `riskDomains` | Any of `health`, `legal`, `safety`, `financial` |
| `sourceCount`, `verification` | Sources used; claims verified, unverified and contradicted |
| `quality` | `depth`, `verification` and `independence`, each 0 to 1, or `null` |
| `provenance` | References to records, at least one |

## Rules

**Status.** `missing` means no claims. `partial` means some claims. `covered` also needs
depth × verification × independence to reach `qualityFloor`. The plan's `unexplored` is written as
`missing` with the gap reason `not-attempted`.

**Frontier.** Every node that is not covered must have a frontier item. The frontier may be empty
only if every node is covered, `exhaustion` is filled in, **and** the caller's `confirmExhaustion`
returns `true`. That function belongs to the saturation gate (`atltuae-gates-007`). Until it exists,
an empty frontier is always refused, whatever the ledger says about itself.

**Provenance.** Every node and frontier item has at least one reference: a `claim`, `source` or
`search` by its `sha256:` content address, or a `document` by path or URL. A node lists each of its
claims, and the verification counts must add up to that list. A node that was attempted and is still
missing must reference the search that was made. The ledger holds references only; the records
belong to the provenance store (`atltuae-provenance-003`). Pass `resolveReference` to refuse
references the store does not hold. Without it, the page says they were not checked.

Titles and questions may come from ingested pages. The renderer shows them as plain text.

The code is MIT; published ledgers are CC-BY-4.0.
