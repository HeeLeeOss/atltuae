# Seeding good deeds from coverage gaps

Task: `atltuae-seed-deeds-023` · Licence: CC-BY-4.0 (the reference script below: MIT, as the
repository's code) · Status of every proposal here: **proposed, not approved, nothing created**

## Read this first

**No coverage ledger exists yet, so no persistent gap has been measured.** `packages/core/ledger`
is not in the repository (`atltuae-ledger-005` is open) and no research cycle has published a
ledger. This document therefore gives:

1. a method for mining the ledger once it exists, with a reference script tested only on made-up
   data; and
2. three **bootstrap candidates** taken from gaps that the planning documents describe. They show
   the proposal format. They are not results of mining, and their evidence is weaker.

## 1. What the ledger must record

`PLAN.md` (*Components*, item 2) gives each node a status, a source count, a verification summary
and a list of open frontier nodes. That is not enough to tell a gap that **resists work** from one
that **nobody has tried**. The method needs the fields below. All names are assumptions, to be
settled in `atltuae-ledger-005`.

One snapshot per cycle, oldest first:

| Field | Meaning | In the plan today? |
|---|---|---|
| `cycle` | Cycle number | Implied |
| `truncated` | The cycle stopped at a budget cap | Plan writes a truncation note |
| `nodes[].id`, `title` | Taxonomy node | Yes |
| `nodes[].parents` | Parent node ids | Yes (tree or DAG) |
| `nodes[].status` | `covered`, `partial`, `missing` or `unexplored` | Yes |
| `nodes[].attempted` | This cycle worked on the node | **No, needed** |
| `nodes[].gapReason` | Why it is still not covered (table below) | **No, needed** |
| `nodes[].riskDomains` | `health`, `legal`, `safety`, `financial` | From the risk router |

## 2. Method

**Persistent gap.** A node that is not `covered` in the newest snapshot and was attempted in at
least **3** cycles since it was last `covered`. Truncated cycles do not count, because running out
of budget says nothing about the node. The threshold is a starting guess, to be tuned after real
cycles.

**What kind of deed.** The reason for the gap decides this. A gap alone does not justify a project.

| `gapReason` | Candidate deed |
|---|---|
| `no-open-source` | Write or compile a new open resource |
| `license-blocked` | Write an independent open resource, or ask rights holders to open theirs. Never copy or ingest the closed one |
| `unverified` | Independent checking: re-derivation, recomputation, second sources |
| `conflicting-sources` | A sourced map of the disagreement, without picking a side |
| anything else, or absent | None. A person diagnoses it first; it may be a fault in the engine |

**Ranking.** `score = attempts × (1 + uncovered descendants) × value`. A person sets `value` from
0 to 3 (default 1; 0 drops the node). The score only orders the review queue. It is not a measure
of need, and a model does not set it.

**Guardrails.** The reviewer records any of these flags, and one flag excludes the candidate:
`malware`, `surveillance`, `disinformation`, `for-profit-primary`, `personal-data`,
`closed-source`, `targets-people`. A candidate with no named public beneficiary is held. A
high-stakes node is marked as needing a credentialed expert. The script does **not** try to detect
harm from titles: keyword matching would miss real cases and give false comfort.

**Human review.** The script reads JSON and prints Markdown. It has no code that creates a
repository, task or issue, and no network access. It never emits "approved". For each candidate a
reviewer:

- [ ] confirms the gap by reading the node's ledger history;
- [ ] searches Hee-Lee Oss and elsewhere for the same work, and records what was searched;
- [ ] names the public beneficiary, and checks that no for-profit is the main one;
- [ ] checks the refusal guardrails and records any flag;
- [ ] checks that the sources and output licence allow the work, with no personal data;
- [ ] for high-stakes surfaces, names the expert, or rejects or holds the candidate;
- [ ] records **accept, reject or hold**, with name, date and reason.

Only an accepted candidate goes on, and a person submits it through the platform's usual intake.
Keep rejections with their reasons and the node id, so the same gap is not proposed again unless
its evidence changes.

**Untrusted text.** Node titles may derive from ingested pages. They are data: the script strips
them to plain characters, and a reviewer must not follow instructions found in them.

**Not covered.** Entries for hard problems go through the plan's admission rules instead.

## 3. Reference script

Save as `seed.mjs` outside the repository and run `node seed.mjs ledger.json review.json`.
`ledger.json` is an array of snapshots. `review.json` is optional and maps a node id to
`{ "value": 2, "beneficiary": "...", "flags": [] }`.

```js
import { readFileSync } from "node:fs";

const [ledgerPath, reviewPath] = process.argv.slice(2);
const snapshots = JSON.parse(readFileSync(ledgerPath, "utf8"));
const review = reviewPath ? JSON.parse(readFileSync(reviewPath, "utf8")) : {};

const MIN_ATTEMPTS = 3;
const HIGH = ["health", "legal", "safety", "financial"];
const DEEDS = new Map([
  ["no-open-source", "Write or compile a new open resource"],
  ["license-blocked", "Write an independent open resource, or ask for an open licence"],
  ["unverified", "Independent checking"],
  ["conflicting-sources", "Sourced map of the disagreement"],
]);
const clean = (s) => String(s).replace(/[^\p{L}\p{M}\p{N} .,()'-]+/gu, " ").trim().slice(0, 120);

const latest = new Map((snapshots.at(-1)?.nodes ?? []).map((n) => [n.id, n]));

function attempts(id) {
  let count = 0;
  for (const snap of snapshots) {
    const node = snap.nodes.find((n) => n.id === id);
    if (node?.status === "covered") count = 0;
    else if (node?.attempted && !snap.truncated) count += 1;
  }
  return count;
}

function uncoveredDescendants(id) {
  const seen = new Set([id]);
  for (const parent of seen) {
    for (const n of latest.values()) if (n.parents?.includes(parent)) seen.add(n.id);
  }
  seen.delete(id);
  return [...seen].filter((d) => latest.get(d).status !== "covered").length;
}

const out = { proposed: [], held: [], excluded: [], diagnose: [] };
for (const node of latest.values()) {
  const tries = attempts(node.id);
  if (node.status === "covered" || tries < MIN_ATTEMPTS) continue;
  const r = review[node.id] ?? {};
  const value = r.value ?? 1;
  const c = { node, tries, below: uncoveredDescendants(node.id), r };
  c.score = tries * (1 + c.below) * value;
  if (r.flags?.length) out.excluded.push({ ...c, why: `flags: ${r.flags.map(clean).join(", ")}` });
  else if (value === 0) out.excluded.push({ ...c, why: "reviewer set value 0" });
  else if (!DEEDS.has(node.gapReason)) out.diagnose.push(c);
  else if (!r.beneficiary) out.held.push(c);
  else out.proposed.push(c);
}

console.log("# Candidate deeds (none approved, none created)");
for (const [group, list] of Object.entries(out)) {
  console.log(`\n## ${group} (${list.length})`);
  list.sort((a, b) => b.score - a.score || String(a.node.id).localeCompare(String(b.node.id)));
  for (const { node, tries, below, score, r, why } of list) {
    console.log(`\n### ${clean(node.title)} [${clean(node.id)}], score ${score}`);
    console.log(`- Evidence: ${node.status} after ${tries} attempts; ${below} uncovered below`);
    console.log(`- Gap reason: ${clean(node.gapReason ?? "not recorded")}`);
    if (DEEDS.has(node.gapReason)) console.log(`- Deed: ${DEEDS.get(node.gapReason)}`);
    console.log(`- Beneficiary: ${r.beneficiary ? clean(r.beneficiary) : "NOT NAMED"}`);
    if (node.riskDomains?.some((d) => HIGH.includes(d)))
      console.log("- HIGH STAKES: credentialed expert review required; informational, not advice");
    if (why) console.log(`- Excluded: ${why}`);
    else console.log("- Decision (accept / reject / hold, name, date, reason): ______");
  }
}
```

## 4. Bootstrap candidates (not ledger-mined)

All three come from this repository's own documents. No partner has asked for any of them
(`verifiedNeed: false`), and nobody has yet searched properly for existing work, which may rule
any of them out. Order is by how ready each looks, not by a score.

### A. Open test set for "does this source support this claim?"

- **Gap:** a citation can exist without supporting its claim. `COMPETITIVE-ANALYSIS.md` §1.4 calls
  this arguably the most important missing metric; `PLAN.md` sets a target of at least 95%.
- **Deed:** a small set of claim and source-passage pairs from openly licensed, non-high-stakes
  material, labelled by people as supports, does not support, or unclear.
- **Beneficiary:** people building or auditing citation checkers, including open-knowledge editors.
- **Why it might matter:** checkers cannot be compared without shared, reusable test cases.
- **Licence and privacy:** record each source's licence; publish only what it allows; no passages
  about private individuals.
- **Risk:** low to medium. Labels need a second reader.
- **Overlap to resolve:** `atltuae-verify-008`, `-eval-025`, `-dataset-024`, and public
  fact-verification datasets.
- **Reject if** an existing open set already serves this purpose.

### B. Portable format for "what is covered and what is missing"

- **Gap:** `COMPETITIVE-ANALYSIS.md` proposes a shared coverage-ledger standard, and `PLAN.md`
  (*Adjacent opportunities*) lists it. The plan reports that no existing system combines a coverage
  ledger with its other safeguards; that does not show that no coverage format exists.
- **Deed:** a short open specification and examples for covered, partial and missing, with
  provenance, for other evidence-synthesis projects to emit.
- **Beneficiary:** living-review and open-knowledge projects. None has been asked.
- **Why it might matter:** readers could compare gaps across projects.
- **Risk:** low. The main risk is a standard nobody adopts.
- **Overlap to resolve:** `atltuae-ledger-005` comes first; this would generalise its schema.
- **Reject if** no outside project wants it, or an existing standard fits.

### C. Index of openly licensed health translations for low-resource languages

- **Gap:** `PLAN.md` asks which low-resource languages most lack vetted health translations. This
  is an example question, **not an observed finding**.
- **Deed:** an inventory only: language, topic, link, publisher, licence, and whether the publisher
  states the translation was reviewed. No new translations, no summaries, no medical advice.
- **Beneficiary:** health educators, librarians and translator communities (none secured).
- **Why it might matter:** it could show where qualified translators are most needed.
- **Risk:** **high-stakes surface.** A missing or wrong entry could mislead. It needs a
  credentialed reviewer before publication, "informational, not advice" framing, and a statement
  that absence from the index is not proof that no translation exists. Note that health is an
  excluded field for hard problems; this would be a separate research deed.
- **Overlap to resolve:** existing public-health and translation-community catalogues.
- **Reject or hold if** no expert is secured or a maintained catalogue already does this.

| Candidate | Reviewer decision (name, date, reason) |
|---|---|
| A | |
| B | |
| C | |

## 5. To turn this into real results

1. Add `attempted` and `gapReason` to the ledger schema in `atltuae-ledger-005`.
2. After at least three non-truncated cycles have attempted the same nodes, run the script.
3. Review the output, replace section 4 with the ledger-mined candidates, and tune the threshold.

## Sources

Only files in this repository: `PLAN.md`, `COMPETITIVE-ANALYSIS.md`, `TASKS.md` and `tasks/`.
Statements about other systems or datasets are those files' and were not checked independently.
No external data was used.
