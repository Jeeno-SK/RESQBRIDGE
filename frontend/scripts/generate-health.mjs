import { readFileSync, writeFileSync } from "node:fs";

const doc = JSON.parse(readFileSync(new URL("../../contracts/openapi.yaml", import.meta.url)));
const entries = Object.entries(doc.paths).filter(([, methods]) => methods.get?.["x-owner"] === "M00");
if (entries.length !== 2) throw new Error("Expected two M00 health operations");
const statuses = new Set();
const paths = {};
for (const [path, { get }] of entries) {
  const name = get.responses["200"].content["application/json"].schema.$ref.split("/").at(-1);
  for (const status of doc.components.schemas[name].properties.status.enum) statuses.add(status);
  paths[get.operationId === "API-001" ? "live" : "ready"] = path;
}
const output = "// Generated from contracts/openapi.yaml\n"
  + "export const healthPaths = " + JSON.stringify(paths) + " as const;\n"
  + "export const healthStatuses = " + JSON.stringify([...statuses]) + " as const;\n";
writeFileSync(new URL("../src/lib/health.generated.ts", import.meta.url), output);
