import {
  STATUSES,
  type CoverageLedger,
  type ProvenanceReference,
  type Status,
  type TaxonomyNode,
} from "./schema.js";
import { parseLedger, qualityScore, type LedgerChecks } from "./validate.js";

const HEADINGS: Record<Status, string> = {
  covered: "Covered",
  partial: "Partly covered",
  missing: "Missing",
};

/**
 * Titles and questions may come from ingested pages, so they are shown as plain text: no markup,
 * links, line breaks, control characters or changes of text direction.
 */
function plain(value: string): string {
  return value
    .replace(/[\s\p{Cc}\u200e\u200f\u202a-\u202e\u2066-\u2069]+/gu, " ")
    .trim()
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/[\\`*_[\]|~$]/g, "\\$&")
    .replace(/:\/\//g, "\\://")
    .replace(/www\./gi, (www) => `${www.slice(0, 3)}\\.`);
}

function references(list: ProvenanceReference[]): string {
  return list
    .map(({ kind, ref }) => `${kind} ${kind === "document" ? plain(ref) : `\`${ref}\``}`)
    .join("; ");
}

/** The ids of the nodes below this one that are not covered. */
function uncoveredBelow(node: TaxonomyNode, nodes: TaxonomyNode[]): string[] {
  const below = new Set([node.id]);
  for (const parent of below) {
    for (const n of nodes) if (n.parents.includes(parent)) below.add(n.id);
  }
  below.delete(node.id);
  return nodes.filter((n) => below.has(n.id) && n.status !== "covered").map((n) => n.id);
}

function renderNode(node: TaxonomyNode, ledger: CoverageLedger): string[] {
  const { verified, unverified, contradicted } = node.verification;
  const below = uncoveredBelow(node, ledger.nodes);
  const lines = [`- **${plain(node.title)}** (\`${node.id}\`)`];
  if (node.parents.length > 0) {
    lines.push(`  - Under: ${node.parents.map((p) => `\`${p}\``).join(", ")}`);
  }
  if (node.riskDomains.length > 0) {
    lines.push(
      `  - **High stakes (${node.riskDomains.join(", ")}):** informational, not advice; needs review by a credentialed expert`,
    );
  }
  if (node.gapReason !== null) lines.push(`  - Why it is not covered: ${node.gapReason}`);
  lines.push(`  - Worked on this cycle: ${node.attempted ? "yes" : "no"}`);
  if (node.status !== "missing") {
    lines.push(
      `  - Claims: ${verified} verified, ${unverified} unverified, ${contradicted} contradicted; sources: ${node.sourceCount}`,
    );
  }
  if (node.quality !== null) {
    const { depth, verification, independence } = node.quality;
    lines.push(
      `  - Quality: ${Number(qualityScore(node.quality).toFixed(3))} (depth ${depth} × verification ${verification} × independence ${independence})`,
    );
  }
  if (below.length > 0) {
    lines.push(`  - Not covered below it: ${below.map((b) => `\`${b}\``).join(", ")}`);
  }
  lines.push(`  - Provenance: ${references(node.provenance)}`);
  return lines;
}

function renderFrontier({ frontier, exhaustion }: CoverageLedger): string[] {
  if (exhaustion !== null) {
    return [
      `Nothing is open under the current taxonomy, as proven by ${plain(exhaustion.provedBy)}. Topics the taxonomy does not name may still be missing.`,
      "",
      `- Provenance: ${references(exhaustion.provenance)}`,
    ];
  }
  return frontier.flatMap((item) => [
    `- **${plain(item.question)}** (\`${item.id}\`)`,
    `  - ${item.kind === "breadth" ? "New ground" : "More depth"}, at \`${item.nodeId}\``,
    `  - Provenance: ${references(item.provenance)}`,
  ]);
}

/** Renders a ledger as Markdown. It validates first, so an invalid ledger cannot be rendered. */
export function renderLedger(value: unknown, checks: LedgerChecks = {}): string {
  const ledger = parseLedger(value, checks);
  const { nodes, frontier } = ledger;
  const withStatus = (status: Status) => nodes.filter((n) => n.status === status);

  const lines = [
    `# Coverage ledger: ${plain(ledger.domain)}`,
    "",
    `Cycle ${ledger.cycle}, generated ${ledger.generatedAt}.`,
    "",
    "This is a map of what has and has not been covered. It is not a final answer.",
    "",
  ];
  if (ledger.truncated !== null) {
    lines.push(`**This cycle was cut short by a budget cap:** ${plain(ledger.truncated)}`, "");
  }
  lines.push(
    "| | Count |",
    "|---|---|",
    ...STATUSES.map((s) => `| ${HEADINGS[s]} | ${withStatus(s).length} of ${nodes.length} |`),
    `| Open on the frontier | ${frontier.length} |`,
    "",
    `A node counts as covered only if depth × verification × independence is at least ${ledger.qualityFloor}.`,
    "",
    "## Frontier: what is still open",
    "",
    ...renderFrontier(ledger),
    "",
  );
  for (const status of ["missing", "partial", "covered"] as const) {
    const group = withStatus(status);
    lines.push(`## ${HEADINGS[status]} (${group.length})`, "");
    lines.push(...(group.length > 0 ? group.flatMap((n) => renderNode(n, ledger)) : ["None."]), "");
  }
  lines.push(
    "## About this ledger",
    "",
    checks.resolveReference
      ? "Every claim, source and search reference above was found in the provenance store."
      : "The references above were **not** checked against a provenance store.",
    "",
    "Licence: CC-BY-4.0.",
    "",
  );
  return lines.join("\n");
}

/** Stores one file. It should refuse to replace an existing file: a published cycle is a record. */
export type WriteArtifact = (name: string, content: string) => void | Promise<void>;

/**
 * Publishes one cycle: the ledger as JSON and the same ledger as a readable page. Nothing is
 * written if the ledger is invalid. Returns the names of the files.
 */
export async function publishLedger(
  value: unknown,
  write: WriteArtifact,
  checks: LedgerChecks = {},
): Promise<string[]> {
  const page = renderLedger(value, checks);
  const data = `${JSON.stringify(value, null, 2)}\n`;
  const name = `cycle-${String((value as CoverageLedger).cycle).padStart(4, "0")}`;
  await write(`${name}.json`, data);
  await write(`${name}.md`, page);
  return [`${name}.json`, `${name}.md`];
}
