import { describe, expect, it } from "vitest";
import { createAnthropicClient } from "../src/index.js";

describe("createAnthropicClient", () => {
  it("identifies its provider", () => {
    expect(createAnthropicClient().provider).toBe("anthropic");
  });
});
