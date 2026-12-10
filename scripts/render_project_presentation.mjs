import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";

const { FileBlob, PresentationFile } = await import(pathToFileURL(
  "C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1209-612-0_26.1209.612.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs",
).href);

const workspaceDir = "D:/KB";
const renderDir = path.join(workspaceDir, ".pptx-build", "rendered");
await fs.mkdir(renderDir, { recursive: true });
const presentation = await PresentationFile.importPptx(await FileBlob.load(path.join(workspaceDir, "output", "pptx", "agentic_rag_project_presentation.pptx")));

for (const [index, slide] of presentation.slides.items.entries()) {
  const png = await presentation.export({ slide, format: "png", scale: 1 });
  await fs.writeFile(path.join(renderDir, `slide-${String(index + 1).padStart(2, "0")}.png`), new Uint8Array(await png.arrayBuffer()));
}
const montage = await presentation.export({ format: "webp", montage: true });
await fs.writeFile(path.join(renderDir, "deck-montage.webp"), new Uint8Array(await montage.arrayBuffer()));
console.log(renderDir);
