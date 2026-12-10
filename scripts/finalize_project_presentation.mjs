import path from "node:path";
import { pathToFileURL } from "node:url";

const { finalizePresentation } = await import(pathToFileURL(
  "C:/Users/ahmed/.codex/plugins/cache/openai-primary-runtime/presentations/26.1209.11012/skills/presentations/container_tools/artifact_tool_utils.mjs",
).href);

const workspaceDir = "D:/KB";
const stagingDir = path.join(workspaceDir, ".pptx-build");
const candidatePath = path.join(stagingDir, "agentic_rag_project_presentation_draft.pptx");
const finalPath = path.join(workspaceDir, "output", "pptx", "agentic_rag_project_presentation.pptx");

const result = await finalizePresentation({
  workspaceDir,
  candidatePath,
  finalPath,
  pythonExecutable: "C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1209-612-0_26.1209.612.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe",
  integrityValidatorPath: "C:/Users/ahmed/.codex/plugins/cache/openai-primary-runtime/presentations/26.1209.11012/skills/presentations/container_tools/inspect_presentation_package_integrity.py",
  layoutValidatorPath: "C:/Users/ahmed/.codex/plugins/cache/openai-primary-runtime/presentations/26.1209.11012/skills/presentations/container_tools/inspect_presentation_layout_geometry.py",
  layoutArgs: ["--expected-slide-size-emu", "12192000,6858000", "--validate-bullet-geometry", "--cover-role", "cover"],
  requestedContentSlideCount: 9,
  requiredNativeTableOwnerSlides: [],
  requiredNativeChartOwnerSlides: [],
  fontPolicy: { basis: "design", families: ["Arial"] },
  expectedSlideSizeEmu: "12192000,6858000",
  verifyArtifactToolImport: true,
  receiptPath: path.join(stagingDir, "agentic_rag_project_presentation.validation.json"),
});

console.log(JSON.stringify(result));
