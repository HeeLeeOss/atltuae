/** The provider-neutral seam: each LLM client lives in `adapters/` and implements this. */
export interface LlmClient {
  readonly provider: string;
}

export function describeClient(client: LlmClient): string {
  return `LLM client: ${client.provider}`;
}
