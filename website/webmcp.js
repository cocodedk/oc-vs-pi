// WebMCP tools for both language pages. No-op when document.modelContext is absent.
(() => {
  const registry = document.modelContext;
  if (!registry || typeof registry.registerTool !== "function") return;

  const table = document.getElementById("results-table");
  const NO_INPUT = { type: "object", properties: {}, additionalProperties: false };
  const READ_ONLY = { readOnlyHint: true };

  function cleanText(el) {
    return el ? el.textContent.replace(/\s+/g, " ").trim() : "";
  }

  async function describe() {
    const heading = document.querySelector("h1");
    const sections = Array.from(document.querySelectorAll("main h2"));
    return {
      ok: true,
      lang: document.documentElement.lang || "en",
      title: document.title,
      heading: cleanText(heading),
      sections: sections.map(cleanText),
      tools: ["describe", "get_results", "get_verdict"],
    };
  }

  async function getResults() {
    if (!table) return { ok: false, model: "", rounds: [] };
    const rows = Array.from(table.querySelectorAll("tbody tr"));
    const rounds = rows.map((row) => ({
      round: Number(row.dataset.round),
      opencode_seconds: Number(row.dataset.opencodeSeconds),
      pi_seconds: Number(row.dataset.piSeconds),
      opencode_calls: Number(row.dataset.opencodeCalls),
      pi_calls: Number(row.dataset.piCalls),
      hidden_checks: row.dataset.hiddenChecks || "",
    }));
    return { ok: true, model: table.dataset.model || "", rounds };
  }

  async function getVerdict() {
    const lang = document.documentElement.lang || "en";
    const section = document.getElementById("verdict");
    if (!section) return { ok: false, lang, verdict: "", points: [] };
    const lead = section.querySelector(".verdict-lead");
    const points = Array.from(section.querySelectorAll(".verdict-points li")).map(cleanText);
    return { ok: Boolean(lead), lang, verdict: cleanText(lead), points };
  }

  const tools = [
    {
      name: "describe",
      title: "Describe this benchmark page",
      description: "Returns the page language, title, main heading, section headings and declared WebMCP tool names for this opencode vs pi benchmark page.",
      inputSchema: NO_INPUT,
      annotations: READ_ONLY,
      execute: describe,
    },
    {
      name: "get_results",
      title: "Get the benchmark rounds",
      description: "Returns the five-round opencode vs pi results table as JSON with the model name, per-round seconds, model calls and hidden check score.",
      inputSchema: NO_INPUT,
      annotations: READ_ONLY,
      execute: getResults,
    },
    {
      name: "get_verdict",
      title: "Get the benchmark verdict",
      description: "Returns this page's verdict as JSON with the lead sentence and the four points on when the result could matter and what it cannot tell you.",
      inputSchema: NO_INPUT,
      annotations: READ_ONLY,
      execute: getVerdict,
    },
  ];

  for (const tool of tools) {
    try {
      Promise.resolve(registry.registerTool(tool)).catch(() => {});
    } catch (_) {
      // A refused tool must not stop the others.
    }
  }
})();
