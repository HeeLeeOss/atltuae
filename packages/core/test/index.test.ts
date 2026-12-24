import { describe, expect, it } from "vitest";
import { describeClient } from "../src/index.js";

describe("describeClient", () => {
  it("names the provider", () => {
    expect(describeClient({ provider: "example" })).toBe("LLM client: example");
  });
});
