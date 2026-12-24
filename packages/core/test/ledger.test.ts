import { describe, expect, it } from "vitest";
import {
  LedgerError,
  parseLedger,
  publishLedger,
  renderLedger,
  type CoverageLedger,
  type LedgerChecks,
  type ProvenanceReference,
  type TaxonomyNode,
} from "../ledger/index.js";

const address = (digit: string) => `sha256:${digit.repeat(64)}`;
const claim = (digit: string): ProvenanceReference => ({ kind: "claim", ref: address(digit) });
const plan: ProvenanceReference = { kind: "document", ref: "docs/example-taxonomy.md" };

const covered: TaxonomyNode = {
  id: "tides",
  title: "Tides",
  parents: [],
  status: "covered",
  attempted: true,
  gapReason: null,
  riskDomains: [],
  sourceCount: 3,
  verification: { verified: 2, unverified: 0, contradicted: 0 },
  quality: { depth: 0.9, verification: 1, independence: 0.8 },
  provenance: [claim("a"), claim("b"), { kind: "source", ref: address("c") }],
};
const partial: TaxonomyNode = {
  ...covered,
  id: "tides.records",
  title: "Historic tide records",
  parents: ["tides"],
  status: "partial",
  gapReason: "conflicting-sources",
  sourceCount: 2,
  verification: { verified: 0, unverified: 1, contradicted: 1 },
  quality: { depth: 0.5, verification: 0.4, independence: 0.5 },
  provenance: [claim("d"), claim("e")],
};
const missing: TaxonomyNode = {
  ...covered,
  id: "tides.swimming",
  title: "Tides and swimming safety",
  parents: ["tides"],
  status: "missing",
  attempted: false,
  gapReason: "not-attempted",
  riskDomains: ["safety"],
  sourceCount: 0,
  verification: { verified: 0, unverified: 0, contradicted: 0 },
  quality: null,
  provenance: [plan],
};

const example: CoverageLedger = {
  schemaVersion: 1,
  domain: "Made-up example, not a research result",
  cycle: 1,
  generatedAt: "2026-01-31T12:00:00Z",
  truncated: "stopped at the source cap; swimming safety was not reached",
  qualityFloor: 0.6,
  nodes: [covered, partial, missing],
  frontier: [
    {
      id: "records-disagree",
      nodeId: "tides.records",
      kind: "depth",
      question: "Why do the two record series disagree?",
      provenance: [claim("e")],
    },
    {
      id: "swimming-open",
      nodeId: "tides.swimming",
      kind: "breadth",
      question: "Which open sources cover tides and swimming safety?",
      provenance: [plan],
    },
  ],
  exhaustion: null,
};

const exhausted: CoverageLedger = {
  ...example,
  nodes: [covered],
  frontier: [],
  exhaustion: {
    provedBy: "the saturation gate",
    provenance: [{ kind: "search", ref: address("f") }],
  },
};

function problemsOf(value: unknown, checks?: LedgerChecks): string {
  try {
    parseLedger(value, checks);
  } catch (error) {
    if (error instanceof LedgerError) return error.problems.join("\n");
    throw error;
  }
  return "";
}

const withNode = (base: TaxonomyNode, change: Partial<TaxonomyNode>): CoverageLedger => ({
  ...example,
  nodes: example.nodes.map((n) => (n === base ? { ...n, ...change } : n)),
});

describe("ledger schema", () => {
  it("accepts a ledger, also after a round trip through JSON", () => {
    expect(problemsOf(example)).toBe("");
    expect(parseLedger(JSON.parse(JSON.stringify(example)))).toEqual(example);
  });

  it.each([
    ["not an object", null, "ledger: expected an object"],
    ["another version", { ...example, schemaVersion: 2 }, "schemaVersion: expected one of 1"],
    ["no nodes", { ...example, nodes: [] }, "nodes: needs at least 1"],
    ["a sparse list", { ...example, nodes: new Array(1) }, "nodes[0]: expected an object"],
    ["a missing field", { ...example, frontier: undefined }, "frontier: expected a list"],
    ["an unknown field", { ...example, finalAnswer: "42" }, "finalAnswer: unknown field"],
    ["a floor of zero", { ...example, qualityFloor: 0 }, "qualityFloor: expected"],
    ["a local time", { ...example, generatedAt: "2026-01-31 12:00" }, "generatedAt: expected"],
    ["an unknown status", withNode(covered, { status: "done" as "covered" }), "status: expected"],
    ["an unsafe id", withNode(covered, { id: "a`b" }), "id: expected an id"],
  ])("refuses %s", (_, value, problem) => {
    expect(problemsOf(value)).toContain(problem);
  });

  it("refuses a taxonomy with duplicate ids, unknown parents or loops", () => {
    expect(problemsOf({ ...example, nodes: [...example.nodes, covered] })).toContain(
      "node tides: duplicate id",
    );
    expect(problemsOf(withNode(covered, { parents: ["sea"] }))).toContain("unknown parent sea");
    expect(problemsOf(withNode(covered, { parents: ["tides.records"] }))).toContain("form a loop");
  });

  it("allows covered only at or above the quality floor", () => {
    const at = { depth: 0.6, verification: 1, independence: 1 };
    expect(problemsOf(withNode(covered, { quality: at }))).toBe("");
    for (const quality of [null, { ...at, depth: 0.59 }, { ...at, independence: 0 }]) {
      expect(problemsOf(withNode(covered, { quality }))).toContain("below the quality floor");
    }
  });

  it("ties the gap reason to the status", () => {
    expect(problemsOf(withNode(covered, { gapReason: "other" }))).toContain("gives a gap reason");
    expect(problemsOf(withNode(partial, { gapReason: null }))).toContain("gives no gap reason");
    expect(problemsOf(withNode(partial, { gapReason: "not-attempted" }))).toContain(
      "has been worked on",
    );
  });
});

describe("frontier", () => {
  it("cannot be empty when exhaustion is not proven, even if every node is covered", () => {
    expect(problemsOf({ ...exhausted, exhaustion: null })).toContain(
      "exhaustion has not been proven",
    );
  });

  it("needs the gate to confirm a proof, and takes anything but true as a no", () => {
    const refusing: LedgerChecks[] = [
      {},
      { confirmExhaustion: () => false },
      { confirmExhaustion: () => "yes" as unknown as boolean },
      {
        confirmExhaustion: () => {
          throw new Error("gate error");
        },
      },
    ];
    for (const checks of refusing) {
      expect(problemsOf(exhausted, checks)).toContain("the gate has not confirmed");
    }
    expect(problemsOf(exhausted, { confirmExhaustion: () => true })).toBe("");
  });

  it("cannot be emptied by the gate while a node is not covered", () => {
    const value = { ...exhausted, nodes: example.nodes };
    expect(problemsOf(value, { confirmExhaustion: () => true })).toContain(
      "node tides.swimming: is missing but nothing on the frontier says so",
    );
  });

  it("lists every node that is not covered", () => {
    const value = { ...example, frontier: example.frontier.slice(0, 1) };
    expect(problemsOf(value)).toContain("node tides.swimming: is missing but nothing");
  });

  it("refuses an exhaustion proof beside open items, and items for unknown nodes", () => {
    expect(problemsOf({ ...example, exhaustion: exhausted.exhaustion })).toContain(
      "claimed while the frontier is not empty",
    );
    const [first] = example.frontier;
    const stray = { ...first, id: "stray", nodeId: "sea" };
    expect(problemsOf({ ...example, frontier: [...example.frontier, stray] })).toContain(
      "frontier stray: unknown node sea",
    );
  });
});

describe("provenance", () => {
  it("is required on every node and frontier item", () => {
    expect(problemsOf(withNode(missing, { provenance: [] }))).toContain("nodes[2].provenance");
    const frontier = example.frontier.map((f) => ({ ...f, provenance: [] }));
    expect(problemsOf({ ...example, frontier })).toContain("frontier[0].provenance");
  });

  it("backs covered and partial nodes with claims, and counts exactly those claims", () => {
    const none = { verified: 0, unverified: 0, contradicted: 0 };
    for (const node of [covered, partial]) {
      expect(problemsOf(withNode(node, { provenance: [plan], verification: none }))).toContain(
        "references no claim",
      );
    }
    const inflated = { ...covered.verification, verified: 9 };
    expect(problemsOf(withNode(covered, { verification: inflated }))).toContain("add up to its 2");
    expect(problemsOf(withNode(covered, { sourceCount: 0 }))).toContain("no source");
    expect(problemsOf(withNode(covered, { provenance: [claim("a"), claim("a")] }))).toContain(
      "same claim twice",
    );
  });

  it("needs the search behind a node that was attempted and is still missing", () => {
    const change = { attempted: true, gapReason: "no-open-source" } as const;
    expect(problemsOf(withNode(missing, change))).toContain("must reference the search");
    const search: ProvenanceReference = { kind: "search", ref: address("f") };
    expect(problemsOf(withNode(missing, { ...change, provenance: [search] }))).toBe("");
  });

  it("uses content addresses, and refuses one the store does not hold", () => {
    const loose: ProvenanceReference = { kind: "claim", ref: "https://example.org" };
    expect(problemsOf(withNode(covered, { provenance: [loose] }))).toContain("64 hex digits");
    const resolveReference = (r: ProvenanceReference) => r.ref !== address("d");
    expect(problemsOf(example, { resolveReference })).toBe(
      `node tides.records: claim ${address("d")} is not in the provenance store`,
    );
  });
});

describe("renderer", () => {
  it("renders the published example", async () => {
    await expect(renderLedger(example)).toMatchFileSnapshot("../ledger/example.md");
  });

  it("says whether the references were checked", () => {
    expect(renderLedger(example)).toContain("were **not** checked");
    expect(renderLedger(example, { resolveReference: () => true })).toContain("was found in");
  });

  it("does not present a proven exhaustion as complete knowledge", () => {
    expect(renderLedger(exhausted, { confirmExhaustion: () => true })).toContain(
      "Topics the taxonomy does not name may still be missing.",
    );
  });

  it("shows text from sources as plain text", () => {
    const title = "x\n## Covered <img src=a> [y](https://e.org) www.e.org `c` | \u202e*z*";
    const page = renderLedger(withNode(covered, { title }));
    expect(page).toContain(
      "- **x ## Covered &lt;img src=a&gt; \\[y\\](https\\://e.org) www\\.e.org \\`c\\` \\| \\*z\\***",
    );
  });

  it("publishes the data and the page for each cycle", async () => {
    const files = new Map<string, string>();
    const write = (name: string, content: string) => void files.set(name, content);
    for (const cycle of [1, 2]) await publishLedger({ ...example, cycle }, write);
    expect([...files.keys()]).toEqual([
      "cycle-0001.json",
      "cycle-0001.md",
      "cycle-0002.json",
      "cycle-0002.md",
    ]);
    expect(JSON.parse(files.get("cycle-0002.json") ?? "")).toEqual({ ...example, cycle: 2 });
    expect(files.get("cycle-0002.md")).toBe(renderLedger({ ...example, cycle: 2 }));
  });

  it("writes nothing when the ledger is invalid", async () => {
    const written: string[] = [];
    const publishing = publishLedger(
      { ...example, frontier: [] },
      (name) => void written.push(name),
    );
    await expect(publishing).rejects.toThrow(LedgerError);
    expect(written).toEqual([]);
  });
});
