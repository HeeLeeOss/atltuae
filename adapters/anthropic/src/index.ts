import type { LlmClient } from "@atltuae/core";

/** Where the Claude/Anthropic specifics will live. It makes no calls yet. */
export function createAnthropicClient(): LlmClient {
  return { provider: "anthropic" };
}
