/**
 * The coverage ledger: one snapshot per cycle of what is covered, partly covered and missing.
 * The rules that tie these fields together are in `validate.ts`, and README.md explains them.
 */

export const SCHEMA_VERSION = 1;

export const STATUSES = ["covered", "partial", "missing"] as const;
export type Status = (typeof STATUSES)[number];

/** Why a node is not covered. */
export const GAP_REASONS = [
  "not-attempted",
  "no-open-source",
  "license-blocked",
  "unverified",
  "conflicting-sources",
  "insufficient-depth",
  "other",
] as const;
export type GapReason = (typeof GAP_REASONS)[number];

/** High-stakes domains. A node tagged with one is labelled as such wherever it is rendered. */
export const RISK_DOMAINS = ["health", "legal", "safety", "financial"] as const;
export type RiskDomain = (typeof RISK_DOMAINS)[number];

/** `breadth` opens new ground; `depth` asks more of a node that already has claims. */
export const FRONTIER_KINDS = ["breadth", "depth"] as const;
export type FrontierKind = (typeof FRONTIER_KINDS)[number];

/**
 * `claim`, `source` and `search` point to a record in the provenance store by content address.
 * `document` names where a taxonomy entry or question came from: a repository path or a URL.
 */
export const REFERENCE_KINDS = ["claim", "source", "search", "document"] as const;
export type ReferenceKind = (typeof REFERENCE_KINDS)[number];

/** A pointer into the provenance store. The ledger never copies the record itself. */
export interface ProvenanceReference {
  kind: ReferenceKind;
  /** `sha256:` and 64 hex digits, or, for a `document`, its path or URL. */
  ref: string;
}

/** Each factor is from 0 to 1. Their product is compared with the ledger's `qualityFloor`. */
export interface Quality {
  depth: number;
  verification: number;
  independence: number;
}

/** How many of the node's claims are in each state. */
export interface VerificationSummary {
  verified: number;
  unverified: number;
  contradicted: number;
}

export interface TaxonomyNode {
  id: string;
  title: string;
  /** Ids of the parent nodes; empty for a root. The taxonomy may be a DAG. */
  parents: string[];
  status: Status;
  /** Whether this cycle worked on the node. */
  attempted: boolean;
  /** Null exactly when the node is covered. */
  gapReason: GapReason | null;
  riskDomains: RiskDomain[];
  sourceCount: number;
  verification: VerificationSummary;
  quality: Quality | null;
  provenance: ProvenanceReference[];
}

/** Something known to be open. */
export interface FrontierItem {
  id: string;
  /** The node it belongs to; for new ground, the node it would sit under. */
  nodeId: string;
  kind: FrontierKind;
  question: string;
  provenance: ProvenanceReference[];
}

/** The record of a proof that nothing is left open. It counts only if the gate confirms it. */
export interface ExhaustionProof {
  provedBy: string;
  provenance: ProvenanceReference[];
}

export interface CoverageLedger {
  schemaVersion: typeof SCHEMA_VERSION;
  domain: string;
  cycle: number;
  /** UTC time, e.g. `2026-01-31T12:00:00Z`. */
  generatedAt: string;
  /** The truncation note if a budget cap stopped the cycle, otherwise null. */
  truncated: string | null;
  /** Above 0, at most 1. Set by governance; there is deliberately no default. */
  qualityFloor: number;
  nodes: TaxonomyNode[];
  frontier: FrontierItem[];
  exhaustion: ExhaustionProof | null;
}
