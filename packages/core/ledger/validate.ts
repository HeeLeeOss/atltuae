import {
  FRONTIER_KINDS,
  GAP_REASONS,
  REFERENCE_KINDS,
  RISK_DOMAINS,
  SCHEMA_VERSION,
  STATUSES,
  type CoverageLedger,
  type ProvenanceReference,
  type Quality,
  type TaxonomyNode,
} from "./schema.js";

export interface LedgerChecks {
  /**
   * The saturation gate's own check. An empty frontier is accepted only when this returns `true`;
   * without it, or if it throws, the ledger counts as not exhausted.
   */
  confirmExhaustion?: (ledger: CoverageLedger) => boolean;
  /** Looks a content-addressed reference up in the provenance store. */
  resolveReference?: (reference: ProvenanceReference) => boolean;
}

export class LedgerError extends Error {
  readonly problems: readonly string[];

  constructor(problems: readonly string[]) {
    super(`Invalid coverage ledger:\n${problems.map((p) => `- ${p}`).join("\n")}`);
    this.name = "LedgerError";
    this.problems = problems;
  }
}

const ID = /^[a-z0-9]+(?:[.-][a-z0-9]+)*$/;
const CONTENT_ADDRESS = /^sha256:[0-9a-f]{64}$/;
const UTC_TIME = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{3})?Z$/;

type Check = (value: unknown, at: string, problems: string[]) => void;

function rule(accepts: (value: unknown) => boolean, expected: string): Check {
  return (value, at, problems) => {
    if (!accepts(value)) problems.push(`${at}: expected ${expected}`);
  };
}

const oneOf = (values: readonly unknown[]): Check =>
  rule((v) => values.includes(v), `one of ${values.join(", ")}`);

const orNull =
  (check: Check): Check =>
  (value, at, problems) => {
    if (value !== null) check(value, at, problems);
  };

const listOf =
  (check: Check, minimum = 0): Check =>
  (value, at, problems) => {
    if (!Array.isArray(value)) {
      problems.push(`${at}: expected a list`);
      return;
    }
    if (value.length < minimum) problems.push(`${at}: needs at least ${minimum} entry`);
    // Array.from, so that holes in a sparse array are checked too.
    Array.from(value).forEach((item, i) => check(item, `${at}[${i}]`, problems));
  };

/** Every field is required and unknown fields are refused, so a misspelt field cannot pass. */
const record =
  <T>(fields: { [K in keyof T]-?: Check }): Check =>
  (value, at, problems) => {
    if (typeof value !== "object" || value === null || Array.isArray(value)) {
      problems.push(`${at}: expected an object`);
      return;
    }
    for (const key of Object.keys(value)) {
      if (!Object.hasOwn(fields, key)) problems.push(`${at}.${key}: unknown field`);
    }
    for (const [key, check] of Object.entries<Check>(fields)) {
      check((value as Record<string, unknown>)[key], `${at}.${key}`, problems);
    }
  };

const text = rule((v) => typeof v === "string" && v.trim() !== "", "non-empty text");
const id = rule((v) => typeof v === "string" && ID.test(v), "an id such as mare-volcanism");
const flag = rule((v) => typeof v === "boolean", "true or false");
const count = rule((v) => Number.isSafeInteger(v) && Number(v) >= 0, "a whole number, 0 or more");
const fraction = rule((v) => typeof v === "number" && v >= 0 && v <= 1, "a number from 0 to 1");
const utcTime = rule(
  (v) => typeof v === "string" && UTC_TIME.test(v) && !Number.isNaN(Date.parse(v)),
  "a UTC time such as 2026-01-31T12:00:00Z",
);

const reference: Check = (value, at, problems) => {
  const before = problems.length;
  record<ProvenanceReference>({ kind: oneOf(REFERENCE_KINDS), ref: text })(value, at, problems);
  if (problems.length > before) return;
  const { kind, ref } = value as ProvenanceReference;
  if (kind !== "document" && !CONTENT_ADDRESS.test(ref)) {
    problems.push(`${at}.ref: a ${kind} is referenced by sha256: and 64 hex digits`);
  }
};
const provenance = listOf(reference, 1);

const ledgerShape = record<CoverageLedger>({
  schemaVersion: oneOf([SCHEMA_VERSION]),
  domain: text,
  cycle: rule((v) => Number.isSafeInteger(v) && Number(v) >= 1, "a whole number, 1 or more"),
  generatedAt: utcTime,
  truncated: orNull(text),
  qualityFloor: rule(
    (v) => typeof v === "number" && v > 0 && v <= 1,
    "a number above 0 and at most 1",
  ),
  nodes: listOf(
    record<TaxonomyNode>({
      id,
      title: text,
      parents: listOf(id),
      status: oneOf(STATUSES),
      attempted: flag,
      gapReason: orNull(oneOf(GAP_REASONS)),
      riskDomains: listOf(oneOf(RISK_DOMAINS)),
      sourceCount: count,
      verification: record<TaxonomyNode["verification"]>({
        verified: count,
        unverified: count,
        contradicted: count,
      }),
      quality: orNull(
        record<Quality>({ depth: fraction, verification: fraction, independence: fraction }),
      ),
      provenance,
    }),
    1,
  ),
  frontier: listOf(
    record<CoverageLedger["frontier"][number]>({
      id,
      nodeId: id,
      kind: oneOf(FRONTIER_KINDS),
      question: text,
      provenance,
    }),
  ),
  exhaustion: orNull(record({ provedBy: text, provenance })),
});

export function qualityScore(quality: Quality): number {
  return quality.depth * quality.verification * quality.independence;
}

function duplicates(values: string[]): string[] {
  return [...new Set(values.filter((v, i) => values.indexOf(v) !== i))];
}

function checkNode(node: TaxonomyNode, floor: number, problems: string[]): void {
  const at = `node ${node.id}`;
  const { verified, unverified, contradicted } = node.verification;
  const claims = node.provenance.filter((p) => p.kind === "claim").map((p) => p.ref);

  if (duplicates(claims).length > 0) problems.push(`${at}: references the same claim twice`);
  if (verified + unverified + contradicted !== claims.length) {
    problems.push(`${at}: the verification counts must add up to its ${claims.length} claims`);
  }
  if (claims.length > 0 && node.sourceCount === 0) {
    problems.push(`${at}: has claims but no source`);
  }

  if (node.status === "missing") {
    if (claims.length > 0) problems.push(`${at}: is missing but has claims; use partial`);
    if (node.attempted && !node.provenance.some((p) => p.kind === "search")) {
      problems.push(`${at}: was attempted and is missing, so it must reference the search made`);
    }
  } else if (claims.length === 0) {
    problems.push(`${at}: is ${node.status} but references no claim`);
  }

  if (node.status === "covered") {
    if (node.gapReason !== null) problems.push(`${at}: is covered but gives a gap reason`);
    if (node.quality === null || qualityScore(node.quality) < floor) {
      problems.push(`${at}: is below the quality floor of ${floor}, so it cannot be covered`);
    }
  } else if (node.gapReason === null) {
    problems.push(`${at}: is ${node.status} but gives no gap reason`);
  }
  if (node.gapReason === "not-attempted" && (node.attempted || claims.length > 0)) {
    problems.push(`${at}: has been worked on, so its gap reason cannot be not-attempted`);
  }
}

function checkTaxonomy(nodes: TaxonomyNode[], problems: string[]): void {
  const ids = new Set(nodes.map((n) => n.id));
  for (const d of duplicates(nodes.map((n) => n.id))) problems.push(`node ${d}: duplicate id`);
  for (const node of nodes) {
    for (const parent of node.parents) {
      if (!ids.has(parent)) problems.push(`node ${node.id}: unknown parent ${parent}`);
    }
  }
  // Repeatedly place nodes whose parents are all placed; whatever is left is in or below a loop.
  let left = nodes;
  for (;;) {
    const waiting = new Set(left.map((n) => n.id));
    const next = left.filter((n) => n.parents.some((p) => waiting.has(p)));
    if (next.length === left.length) break;
    left = next;
  }
  if (left.length > 0) {
    problems.push(`taxonomy: parents form a loop among ${left.map((n) => n.id).join(", ")}`);
  }
}

function confirmed(ledger: CoverageLedger, confirm: LedgerChecks["confirmExhaustion"]): boolean {
  try {
    return confirm?.(ledger) === true;
  } catch {
    return false;
  }
}

function checkFrontier(ledger: CoverageLedger, checks: LedgerChecks, problems: string[]): void {
  const { nodes, frontier, exhaustion } = ledger;
  const ids = new Set(nodes.map((n) => n.id));
  for (const d of duplicates(frontier.map((f) => f.id))) {
    problems.push(`frontier ${d}: duplicate id`);
  }
  for (const item of frontier) {
    if (!ids.has(item.nodeId)) problems.push(`frontier ${item.id}: unknown node ${item.nodeId}`);
  }

  const open = new Set(frontier.map((f) => f.nodeId));
  for (const node of nodes) {
    if (node.status !== "covered" && !open.has(node.id)) {
      problems.push(`node ${node.id}: is ${node.status} but nothing on the frontier says so`);
    }
  }

  if (frontier.length > 0) {
    if (exhaustion !== null) problems.push("exhaustion: claimed while the frontier is not empty");
  } else if (exhaustion === null) {
    problems.push("frontier: is empty, but exhaustion has not been proven");
  } else if (problems.length === 0 && !confirmed(ledger, checks.confirmExhaustion)) {
    problems.push("frontier: is empty, but the gate has not confirmed the exhaustion proof");
  }
}

function checkReferences(ledger: CoverageLedger, checks: LedgerChecks, problems: string[]): void {
  const { resolveReference } = checks;
  if (!resolveReference) return;
  const entries: [string, ProvenanceReference[]][] = [
    ...ledger.nodes.map((n): [string, ProvenanceReference[]] => [`node ${n.id}`, n.provenance]),
    ...ledger.frontier.map((f): [string, ProvenanceReference[]] => [
      `frontier ${f.id}`,
      f.provenance,
    ]),
    ["exhaustion", ledger.exhaustion?.provenance ?? []],
  ];
  for (const [at, references] of entries) {
    for (const r of references) {
      if (r.kind !== "document" && resolveReference(r) !== true) {
        problems.push(`${at}: ${r.kind} ${r.ref} is not in the provenance store`);
      }
    }
  }
}

/** Returns the value as a ledger, or throws a `LedgerError` that lists what is wrong with it. */
export function parseLedger(value: unknown, checks: LedgerChecks = {}): CoverageLedger {
  const problems: string[] = [];
  ledgerShape(value, "ledger", problems);
  if (problems.length > 0) throw new LedgerError(problems);

  const ledger = value as CoverageLedger;
  checkTaxonomy(ledger.nodes, problems);
  for (const node of ledger.nodes) checkNode(node, ledger.qualityFloor, problems);
  checkReferences(ledger, checks, problems);
  checkFrontier(ledger, checks, problems);
  if (problems.length > 0) throw new LedgerError(problems);
  return ledger;
}
