import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";

const { Presentation, PresentationFile } = await import(pathToFileURL(
  "C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1209-612-0_26.1209.612.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs",
).href);
const { resolvePresentationFont } = await import(pathToFileURL(
  "C:/Users/ahmed/.codex/plugins/cache/openai-primary-runtime/presentations/26.1209.11012/skills/presentations/container_tools/artifact_tool_utils.mjs",
).href);

const workspaceDir = "D:/KB";
const draftDir = path.join(workspaceDir, ".pptx-build");
const outputDir = path.join(workspaceDir, "output", "pptx");
const draftPptx = path.join(draftDir, "agentic_rag_project_presentation_draft.pptx");
const fontFamily = resolvePresentationFont();

const C = {
  navy: "#0B1F33",
  ink: "#152B3F",
  blue: "#0B5CAD",
  cyan: "#33B5E5",
  teal: "#2BB673",
  gold: "#F4B942",
  red: "#C94C4C",
  white: "#FFFFFF",
  light: "#F5F8FB",
  paleBlue: "#EAF3FB",
  paleTeal: "#E8F7F0",
  paleGold: "#FFF6DF",
  muted: "#5B7083",
  line: "#D9E2EC",
};

const W = 1280;
const H = 720;
const M = 64;
const FOOTER_Y = 684;

const noLine = { style: "solid", fill: "none", width: 0 };

function addText(slide, text, x, y, w, h, style = {}) {
  const shape = slide.shapes.add({
    geometry: "textbox",
    position: { left: x, top: y, width: w, height: h },
    fill: "none",
    line: noLine,
  });
  shape.text = text;
  shape.text.style = { fontFamily, fontSize: "17pt", color: C.ink, ...style };
  return shape;
}

function addBox(slide, x, y, w, h, fill, radius = false, lineFill = "none") {
  const shape = slide.shapes.add({
    geometry: radius ? "roundRect" : "rect",
    position: { left: x, top: y, width: w, height: h },
    fill,
    line: { style: "solid", fill: lineFill, width: lineFill === "none" ? 0 : 1 },
  });
  return shape;
}

function addCircle(slide, x, y, d, fill, lineFill = "none") {
  return slide.shapes.add({
    geometry: "ellipse",
    position: { left: x, top: y, width: d, height: d },
    fill,
    line: { style: "solid", fill: lineFill, width: lineFill === "none" ? 0 : 1 },
  });
}

function addRule(slide, x, y, w, color = C.blue, thickness = 3) {
  addBox(slide, x, y, w, thickness, color);
}

function addFooter(slide, number, section) {
  addRule(slide, M, 658, W - (M * 2), C.line, 1);
  addText(slide, section, M, FOOTER_Y, 520, 18, { fontSize: "8.5pt", color: C.muted });
  addText(slide, String(number), W - M - 30, FOOTER_Y, 30, 18, { fontSize: "8.5pt", color: C.muted, align: "right" });
}

function addTitle(slide, title, subtitle = "") {
  addText(slide, title, M, 42, W - (M * 2), 48, { fontSize: "28pt", bold: true, color: C.ink });
  if (subtitle) addText(slide, subtitle, M, 92, W - (M * 2), 30, { fontSize: "14pt", color: C.muted });
  addRule(slide, M, 130, 86, C.blue, 4);
}

function addNotes(slide, notes) {
  slide.speakerNotes.text = notes;
  slide.speakerNotes.setVisible(true);
}

function addPill(slide, text, x, y, w, fill, color = C.ink) {
  addBox(slide, x, y, w, 28, fill, true);
  addText(slide, text, x + 10, y + 5, w - 20, 18, { fontSize: "9.5pt", bold: true, color, align: "center" });
}

function addStep(slide, number, title, body, x, y, w, fill, accent) {
  addBox(slide, x, y, w, 150, fill, true);
  addCircle(slide, x + 18, y + 18, 34, accent);
  addText(slide, String(number), x + 18, y + 25, 34, 20, { fontSize: "14pt", bold: true, color: C.white, align: "center" });
  addText(slide, title, x + 66, y + 20, w - 84, 24, { fontSize: "15pt", bold: true, color: C.ink });
  addText(slide, body, x + 18, y + 68, w - 36, 64, { fontSize: "12pt", color: C.muted });
}

function addAgent(slide, name, body, x, y, w, fill, accent) {
  addBox(slide, x, y, w, 92, fill, true);
  addText(slide, name, x + 16, y + 14, w - 32, 24, { fontSize: "14pt", bold: true, color: accent });
  addText(slide, body, x + 16, y + 44, w - 32, 34, { fontSize: "10.5pt", color: C.ink });
}

function makeSlide(deck, background = C.white) {
  const slide = deck.slides.add();
  slide.background.fill = background;
  return slide;
}

async function build() {
  await fs.mkdir(draftDir, { recursive: true });
  await fs.mkdir(outputDir, { recursive: true });

  const deck = Presentation.create({ slideSize: { width: W, height: H } });

  // 1. Cover
  {
    const slide = makeSlide(deck, C.navy);
    addText(slide, "KBAI FINAL PROJECT", M, 72, 300, 22, { fontSize: "11pt", bold: true, color: C.cyan });
    addText(slide, "Agentic RAG\nSystem", M, 128, 520, 150, { fontSize: "42pt", bold: true, color: C.white });
    addText(slide, "How nine AI agents turn uploaded documents into cited answers", M, 306, 500, 52, { fontSize: "19pt", color: "#C9D8E8" });
    addText(slide, "Class presentation", M, 606, 300, 22, { fontSize: "12pt", color: "#9FB3C8" });
    addText(slide, "Python · Streamlit · Groq · local embeddings", M, 634, 500, 22, { fontSize: "10.5pt", color: "#9FB3C8" });

    addCircle(slide, 842, 270, 116, C.blue);
    addText(slide, "ANSWER", 842, 311, 116, 24, { fontSize: "15pt", bold: true, color: C.white, align: "center" });
    const nodes = [
      [760, 150, "Router", C.cyan], [920, 150, "Planner", C.teal], [1035, 240, "Retriever", C.gold],
      [1045, 370, "Grader", C.red], [930, 470, "Verifier", C.cyan], [760, 470, "Generator", C.teal],
      [640, 370, "Reranker", C.gold], [650, 240, "Rewriter", C.red], [842, 105, "Supervisor", C.white],
    ];
    for (const [x, y, label, fill] of nodes) {
      addCircle(slide, x, y, 72, fill === C.white ? "#29445E" : fill);
      addText(slide, label, x - 10, y + 82, 92, 18, { fontSize: "9pt", color: "#C9D8E8", align: "center" });
      const connectorStart = Math.min(x + 36, 900);
      const connectorWidth = Math.abs(900 - (x + 36));
      if (connectorWidth > 2) addBox(slide, connectorStart, y + 36, connectorWidth, 2, "#44617D");
    }
    addNotes(slide, "Opening: introduce the project as a document-grounded question-answering system.\n\nSources\n- D:/KB/PROJECT_REPORT.md\n- D:/KB/app.py\n- D:/KB/src/agents/");
  }

  // 2. Problem
  {
    const slide = makeSlide(deck, C.light);
    addTitle(slide, "A chatbot can answer without proving the source", "The project adds a grounded evidence layer before generation");
    addBox(slide, M, 178, 520, 360, C.white, true);
    addText(slide, "Without retrieval", M + 28, 206, 460, 30, { fontSize: "19pt", bold: true, color: C.red });
    addRule(slide, M + 28, 248, 90, C.red, 3);
    addText(slide, "Documents outside the model remain invisible\n\nA plausible answer may still be unsupported\n\nThe audience cannot inspect the evidence", M + 28, 280, 440, 170, { fontSize: "16pt", color: C.ink });
    addPill(slide, "Hard to trust", M + 28, 480, 130, C.paleGold, C.red);

    addBox(slide, 696, 178, 520, 360, C.white, true);
    addText(slide, "Our target", 724, 206, 460, 30, { fontSize: "19pt", bold: true, color: C.teal });
    addRule(slide, 724, 248, 90, C.teal, 3);
    addText(slide, "Retrieve relevant evidence from uploaded files\n\nLet agents choose the next safe step\n\nReturn citations, excerpts, and an explicit abstention when evidence is missing", 724, 280, 440, 170, { fontSize: "16pt", color: C.ink });
    addPill(slide, "Inspectable", 724, 480, 130, C.paleTeal, C.teal);
    addFooter(slide, 2, "Why this project");
    addNotes(slide, "Explain the motivation: a normal chatbot can produce fluent text, but the project requires document-grounded answers and inspectable evidence.\n\nSources\n- D:/KB/PROJECT_REPORT.md\n- C:/Users/ahmed/Downloads/KBAI_Final_Project.pdf");
  }

  // 3. RAG concept
  {
    const slide = makeSlide(deck, C.white);
    addTitle(slide, "RAG adds a grounded evidence layer", "Retrieval happens before generation");
    addStep(slide, 1, "Ingest", "Parse PDF, TXT, and Markdown files into page-aware chunks", M, 188, 258, C.paleBlue, C.blue);
    addStep(slide, 2, "Retrieve", "Search by meaning, exact terms, or a hybrid score", 346, 188, 258, C.paleTeal, C.teal);
    addStep(slide, 3, "Generate", "Give accepted evidence to the language model", 692, 188, 258, C.paleGold, C.gold);
    addStep(slide, 4, "Verify", "Check support, citations, and completeness", 1038, 188, 178, "#FDECEF", C.red);
    addBox(slide, M, 398, W - (M * 2), 136, C.navy, true);
    addText(slide, "User question", 92, 431, 170, 24, { fontSize: "16pt", bold: true, color: C.white, align: "center" });
    addText(slide, "→", 278, 426, 40, 30, { fontSize: "22pt", bold: true, color: C.cyan, align: "center" });
    addText(slide, "Relevant chunks", 336, 431, 190, 24, { fontSize: "16pt", bold: true, color: C.white, align: "center" });
    addText(slide, "→", 548, 426, 40, 30, { fontSize: "22pt", bold: true, color: C.cyan, align: "center" });
    addText(slide, "Cited answer", 608, 431, 180, 24, { fontSize: "16pt", bold: true, color: C.white, align: "center" });
    addText(slide, "→", 808, 426, 40, 30, { fontSize: "22pt", bold: true, color: C.cyan, align: "center" });
    addText(slide, "Inspectable sources", 870, 431, 250, 24, { fontSize: "16pt", bold: true, color: C.white, align: "center" });
    addText(slide, "The model sees a small evidence set instead of the entire document collection.", M, 570, W - (M * 2), 30, { fontSize: "15pt", color: C.muted, align: "center" });
    addFooter(slide, 3, "How RAG works");
    addNotes(slide, "Use this slide to define RAG in one sentence: retrieve evidence, then generate from that evidence.\n\nSources\n- D:/KB/src/ingestion.py\n- D:/KB/src/indexer.py\n- D:/KB/src/agents/generator.py");
  }

  // 4. Indexing
  {
    const slide = makeSlide(deck, C.light);
    addTitle(slide, "The knowledge base turns files into searchable evidence", "Every chunk keeps its document and page identity");
    const xs = [M, 302, 540, 778, 1016];
    const labels = [
      ["Upload", "PDF · TXT · MD", C.blue, C.paleBlue],
      ["Parse", "Extract text and page numbers", C.teal, C.paleTeal],
      ["Chunk", "800 characters with 120 overlap", C.gold, C.paleGold],
      ["Embed", "MiniLM vector per chunk", C.red, "#FDECEF"],
      ["Save", "vectors.npy + metadata.json", C.blue, C.paleBlue],
    ];
    for (let i = 0; i < labels.length; i++) {
      const [title, body, accent, fill] = labels[i];
      addBox(slide, xs[i], 212, i === 4 ? 200 : 210, 150, fill, true);
      addText(slide, title, xs[i] + 18, 232, (i === 4 ? 164 : 174), 26, { fontSize: "17pt", bold: true, color: accent });
      addText(slide, body, xs[i] + 18, 284, (i === 4 ? 164 : 174), 52, { fontSize: "12.5pt", color: C.ink });
      if (i < labels.length - 1) addText(slide, "→", xs[i] + (i === 3 ? 214 : 224), 267, 22, 26, { fontSize: "18pt", bold: true, color: C.muted, align: "center" });
    }
    addBox(slide, M, 426, W - (M * 2), 132, C.white, true);
    addText(slide, "Current local snapshot", M + 26, 448, 250, 24, { fontSize: "16pt", bold: true, color: C.ink });
    addText(slide, "21 documents  ·  44 chunks  ·  384 values per vector", M + 26, 492, 580, 28, { fontSize: "18pt", bold: true, color: C.blue });
    addText(slide, "No external database: NumPy stores vectors and JSON stores text plus metadata.", 710, 458, 430, 58, { fontSize: "14pt", color: C.muted });
    addFooter(slide, 4, "Knowledge base");
    addNotes(slide, "Explain that indexing runs when files are uploaded or the index is rebuilt. The current workspace snapshot contains 21 indexed documents and 44 chunks.\n\nSources\n- D:/KB/src/ingestion.py\n- D:/KB/src/indexer.py\n- D:/KB/data/index/metadata.json\n- D:/KB/data/index/vectors.npy");
  }

  // 5. Retrieval
  {
    const slide = makeSlide(deck, C.white);
    addTitle(slide, "Hybrid retrieval balances meaning and exact terms", "The user can change Top-K, retrieval mode, and semantic weight");
    addBox(slide, M, 176, 328, 300, C.paleBlue, true);
    addText(slide, "Semantic search", M + 24, 204, 270, 28, { fontSize: "19pt", bold: true, color: C.blue });
    addText(slide, "Embeds the question and each chunk, then compares vector direction with cosine similarity.", M + 24, 260, 280, 100, { fontSize: "15pt", color: C.ink });
    addPill(slide, "Finds related meaning", M + 24, 400, 190, C.white, C.blue);

    addBox(slide, 476, 176, 328, 300, C.paleGold, true);
    addText(slide, "Keyword search", 500, 204, 270, 28, { fontSize: "19pt", bold: true, color: "#B97900" });
    addText(slide, "Uses a manual BM25-style score to reward important exact terms such as API names and error classes.", 500, 260, 280, 100, { fontSize: "15pt", color: C.ink });
    addPill(slide, "Finds exact terms", 500, 400, 170, C.white, "#B97900");

    addBox(slide, 896, 176, 320, 300, C.paleTeal, true);
    addText(slide, "Hybrid score", 920, 204, 270, 28, { fontSize: "19pt", bold: true, color: C.teal });
    addText(slide, "semantic × α\n+\nkeyword × (1 − α)", 920, 274, 260, 100, { fontSize: "18pt", bold: true, color: C.ink, align: "center" });
    addPill(slide, "Default α = 0.65", 920, 400, 160, C.white, C.teal);
    addText(slide, "The Retriever merges query variants; the Reranker reorders candidates; the Grader accepts evidence.", M, 540, W - (M * 2), 44, { fontSize: "15pt", color: C.muted, align: "center" });
    addFooter(slide, 5, "Retrieval");
    addNotes(slide, "Explain why the project uses both semantic and keyword search: meaning helps with paraphrases; keywords help with exact technical names.\n\nSources\n- D:/KB/src/indexer.py\n- D:/KB/src/agents/retriever.py\n- D:/KB/src/agents/reranker.py\n- D:/KB/src/agents/grader.py");
  }

  // 6. Agents
  {
    const slide = makeSlide(deck, C.light);
    addTitle(slide, "Nine agents share one state and each owns one decision", "The agents are separate Python modules with a common run(state) interface");
    addBox(slide, 426, 166, 428, 70, C.navy, true);
    addText(slide, "SUPERVISOR", 452, 187, 376, 28, { fontSize: "18pt", bold: true, color: C.white, align: "center" });
    addAgent(slide, "Router", "Classifies the request", M, 276, 250, C.white, C.blue);
    addAgent(slide, "Planner", "Splits complex questions", 286, 276, 250, C.white, C.teal);
    addAgent(slide, "Query Rewriter", "Improves weak searches", 572, 276, 250, C.white, C.gold);
    addAgent(slide, "Retriever", "Finds candidate chunks", 858, 276, 250, C.white, C.blue);
    addAgent(slide, "Reranker", "Refines relevance order", M, 402, 250, C.white, C.teal);
    addAgent(slide, "Grader", "Accepts or rejects evidence", 286, 402, 250, C.white, C.gold);
    addAgent(slide, "Generator", "Writes the cited answer", 572, 402, 250, C.white, C.red);
    addAgent(slide, "Verifier", "Checks support and citations", 858, 402, 250, C.white, C.blue);
    addText(slide, "Shared state carries route, queries, evidence, answer, citations, retries, and concise activity events.", M, 558, W - (M * 2), 30, { fontSize: "15pt", color: C.muted, align: "center" });
    addFooter(slide, 6, "Agent architecture");
    addNotes(slide, "Walk through the agents by responsibility rather than reading every name. The important idea is that each module makes one explicit decision and returns structured data to the shared state.\n\nSources\n- D:/KB/src/models.py\n- D:/KB/src/agents/base.py\n- D:/KB/src/agents/");
  }

  // 7. Workflow
  {
    const slide = makeSlide(deck, C.white);
    addTitle(slide, "The Supervisor chooses the shortest safe workflow", "Different questions follow different paths");
    addBox(slide, M, 184, 330, 330, C.paleBlue, true);
    addText(slide, "General question", M + 24, 210, 280, 26, { fontSize: "18pt", bold: true, color: C.blue });
    addText(slide, "Router\n↓\nGenerator\n↓\nVerifier", M + 90, 272, 150, 170, { fontSize: "19pt", bold: true, color: C.ink, align: "center" });
    addText(slide, "No document citations are invented.", M + 24, 464, 280, 24, { fontSize: "12pt", color: C.muted, align: "center" });

    addBox(slide, 474, 184, 330, 330, C.paleTeal, true);
    addText(slide, "Knowledge question", 498, 210, 280, 26, { fontSize: "18pt", bold: true, color: C.teal });
    addText(slide, "Planner → Rewriter (when needed)\n↓\nRetriever → Reranker → Grader\n↓\nGenerator → Verifier", 498, 270, 282, 126, { fontSize: "15pt", bold: true, color: C.ink, align: "center" });
    addText(slide, "Returns accepted chunks and citations.", 498, 464, 282, 24, { fontSize: "12pt", color: C.muted, align: "center" });

    addBox(slide, 894, 184, 322, 330, "#FDECEF", true);
    addText(slide, "Clarification or failure", 918, 210, 274, 26, { fontSize: "18pt", bold: true, color: C.red });
    addText(slide, "Ambiguous request\n↓\nAsk the user\n\nInsufficient evidence\n↓\nRewrite and retry", 918, 270, 274, 150, { fontSize: "16pt", bold: true, color: C.ink, align: "center" });
    addPill(slide, "Max 3 retrieval rounds", 946, 462, 210, C.white, C.red);
    addFooter(slide, 7, "Supervisor workflow");
    addNotes(slide, "Emphasize that agentic behavior means conditional decisions. The Supervisor does not run every agent in the same order for every question.\n\nSources\n- D:/KB/src/agents/supervisor.py\n- D:/KB/src/agents/router.py\n- D:/KB/src/agents/verifier.py");
  }

  // 8. UI and citations
  {
    const slide = makeSlide(deck, C.light);
    addTitle(slide, "The Chat page makes the workflow visible", "The interface exposes progress and evidence without exposing private chain-of-thought");
    addBox(slide, M, 170, 690, 402, C.white, true);
    addText(slide, "Chat", M + 24, 194, 200, 28, { fontSize: "18pt", bold: true, color: C.ink });
    addBox(slide, M + 24, 248, 420, 76, C.paleBlue, true);
    addText(slide, "What does a Python function return without return?", M + 42, 273, 384, 30, { fontSize: "14pt", color: C.ink });
    addBox(slide, M + 74, 354, 528, 102, C.navy, true);
    addText(slide, "A function without a return statement returns None.", M + 96, 378, 486, 28, { fontSize: "16pt", bold: true, color: C.white });
    addText(slide, "[python_functions.md | 3b92-c1 | page 1]", M + 96, 422, 486, 22, { fontSize: "11pt", color: C.cyan });
    addText(slide, "Sources tab → document · chunk ID · page · excerpt", M + 24, 514, 620, 24, { fontSize: "12pt", color: C.muted });

    addBox(slide, 790, 170, 426, 402, C.navy, true);
    addText(slide, "Live agent activity", 818, 194, 350, 28, { fontSize: "18pt", bold: true, color: C.white });
    const activity = ["Supervisor", "Router", "Retriever", "Grader", "Generator", "Verifier"];
    activity.forEach((name, i) => {
      const y = 250 + i * 45;
      const fill = i < 4 ? C.teal : (i === 4 ? C.cyan : "#36516C");
      addCircle(slide, 820, y, 18, fill);
      addText(slide, i < 4 ? "✓" : (i === 4 ? "↻" : "·"), 820, y + 1, 18, 16, { fontSize: "9pt", bold: true, color: C.white, align: "center" });
      addText(slide, name, 854, y - 1, 210, 20, { fontSize: "13pt", color: C.white, bold: i === 4 });
      addText(slide, i < 4 ? "completed" : (i === 4 ? "working now" : "queued"), 1060, y + 1, 120, 18, { fontSize: "9pt", color: "#A9BCDA", align: "right" });
    });
    addFooter(slide, 8, "Chat experience");
    addNotes(slide, "Show how a presenter can demonstrate the system: ask a question, watch the timeline, then open Sources to inspect the exact evidence. The UI logs concise events, not private reasoning.\n\nSources\n- D:/KB/app.py\n- D:/KB/src/agents/base.py\n- D:/KB/src/agents/generator.py\n- D:/KB/src/agents/verifier.py");
  }

  // 9. Evaluation
  {
    const slide = makeSlide(deck, C.white);
    addTitle(slide, "We compare the same question across three modes", "The Evaluation tab runs one user question at a time");
    const x0 = M, y0 = 184, rowH = 58;
    const cols = ["Dimension", "Direct LLM", "Traditional RAG", "Agentic RAG"];
    const widths = [250, 270, 300, 332];
    let x = x0;
    for (let i = 0; i < cols.length; i++) {
      addBox(slide, x, y0, widths[i], rowH, C.navy);
      addText(slide, cols[i], x + 14, y0 + 18, widths[i] - 28, 22, { fontSize: "13pt", bold: true, color: C.white, align: i === 0 ? "left" : "center" });
      x += widths[i];
    }
    const rows = [
      ["Context", "Question only", "Retrieved chunks", "Accepted evidence + history"],
      ["Decision logic", "None", "One retrieval pass", "Conditional agent workflow"],
      ["Citations", "None", "Prompted", "Generated and verified"],
      ["Retry behavior", "None", "None", "Rewrite and retrieve again"],
    ];
    rows.forEach((row, ri) => {
      let xx = x0;
      row.forEach((cell, ci) => {
        const fill = ri % 2 === 0 ? C.light : C.white;
        addBox(slide, xx, y0 + rowH + ri * rowH, widths[ci], rowH, fill, false, C.line);
        addText(slide, cell, xx + 14, y0 + rowH + ri * rowH + 17, widths[ci] - 28, 26, { fontSize: "12pt", color: ci === 0 ? C.ink : C.muted, bold: ci === 0, align: ci === 0 ? "left" : "center" });
        xx += widths[ci];
      });
    });
    addText(slide, "Tracked metrics", M, 470, 220, 24, { fontSize: "16pt", bold: true, color: C.blue });
    addPill(slide, "Correctness", 260, 466, 130, C.paleBlue, C.blue);
    addPill(slide, "Citation validity", 404, 466, 150, C.paleTeal, C.teal);
    addPill(slide, "Latency", 568, 466, 100, C.paleGold, "#B97900");
    addPill(slide, "Agent calls", 682, 466, 118, "#FDECEF", C.red);
    addPill(slide, "Retrieval rounds", 814, 466, 158, C.paleBlue, C.blue);
    addPill(slide, "Token usage", 986, 466, 130, C.paleTeal, C.teal);
    addText(slide, "The comparison answers: what does agentic orchestration add beyond a single retrieval pass?", M, 560, W - (M * 2), 28, { fontSize: "15pt", color: C.muted, align: "center" });
    addFooter(slide, 9, "Evaluation");
    addNotes(slide, "This slide explains the comparison design without inventing performance results. The same user question goes through three modes.\n\nSources\n- D:/KB/app.py\n- D:/KB/src/evaluation.py\n- D:/KB/src/orchestrator.py");
  }

  // 10. Demo and takeaways
  {
    const slide = makeSlide(deck, C.navy);
    addText(slide, "Demo flow", M, 58, 300, 24, { fontSize: "12pt", bold: true, color: C.cyan });
    addText(slide, "From upload to verified answer", M, 94, 720, 50, { fontSize: "31pt", bold: true, color: C.white });
    const demo = [
      ["1", "Upload", "Add a PDF, TXT, or Markdown file"],
      ["2", "Ask", "Enter a question in Chat"],
      ["3", "Watch", "Follow the live agent timeline"],
      ["4", "Inspect", "Open Sources for page and chunk evidence"],
      ["5", "Compare", "Run Direct, Traditional, and Agentic RAG"],
    ];
    demo.forEach(([n, title, body], i) => {
      const y = 190 + i * 70;
      addCircle(slide, M, y, 34, i === 4 ? C.gold : C.blue);
      addText(slide, n, M, y + 7, 34, 20, { fontSize: "13pt", bold: true, color: C.white, align: "center" });
      addText(slide, title, M + 56, y - 2, 140, 24, { fontSize: "16pt", bold: true, color: C.white });
      addText(slide, body, M + 210, y, 480, 22, { fontSize: "13pt", color: "#C9D8E8" });
    });
    addBox(slide, 800, 176, 408, 356, "#142D46", true);
    addText(slide, "Key takeaways", 832, 210, 340, 28, { fontSize: "20pt", bold: true, color: C.white });
    addRule(slide, 832, 252, 90, C.cyan, 3);
    addText(slide, "RAG grounds answers in uploaded evidence\n\nAgents make conditional decisions\n\nCitations make the answer inspectable\n\nBounded retries keep the workflow safe", 832, 286, 320, 190, { fontSize: "16pt", color: "#C9D8E8" });
    addText(slide, "Questions?", M, 622, 220, 30, { fontSize: "22pt", bold: true, color: C.gold });
    addNotes(slide, "Close by demonstrating the five steps. Leave time for questions about why retrieval, agents, and verification are separate.\n\nSources\n- D:/KB/PROJECT_REPORT.md\n- D:/KB/README.md");
  }

  const pptx = await PresentationFile.exportPptx(deck);
  await pptx.save(draftPptx);
  console.log(JSON.stringify({ draftPptx, slides: deck.slides.items.length, fontFamily }));
}

build().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
