import { readFileSync, writeFileSync } from "node:fs";

const contract = JSON.parse(readFileSync(new URL("../../contracts/openapi.yaml", import.meta.url)));
const operations = {};
for (const [path, methods] of Object.entries(contract.paths)) {
  for (const operation of Object.values(methods)) {
    const number = Number(operation.operationId.slice(4));
    if ((number >= 3 && number <= 22) || (number >= 27 && number <= 34) || (number >= 38 && number <= 41)
      || (number >= 54 && number <= 63) || (number >= 75 && number <= 78) || number === 91 || number === 92) {
      operations[operation.operationId] = path;
    }
  }
}

function type(schema) {
  if (schema.$ref) return schema.$ref.split("/").at(-1).replace("-", "");
  if (schema.anyOf) return schema.anyOf.map(type).join(" | ");
  if (Array.isArray(schema.type)) return schema.type.map((item) => item === "null" ? "null" : type({ ...schema, type: item })).join(" | ");
  if (schema.const !== undefined) return JSON.stringify(schema.const);
  if (schema.prefixItems) return `[${schema.prefixItems.map(type).join(", ")}]`;
  if (schema.enum) return schema.enum.map((item) => JSON.stringify(item)).join(" | ");
  if (schema.type === "integer") return "number";
  if (schema.type === "array") return `Array<${type(schema.items)}>`;
  if (schema.type === "object") {
    if (schema.additionalProperties && typeof schema.additionalProperties === "object") return `Record<string, ${type(schema.additionalProperties)}>`;
    return "{ " + Object.entries(schema.properties).map(([key, field]) =>
      `${key}${schema.required.includes(key) ? "" : "?"}: ${type(field)};`).join(" ") + " }";
  }
  if (["string", "number", "boolean", "null"].includes(schema.type)) return schema.type;
  throw new Error(`Unsupported identity schema type ${schema.type}`);
}

const schemas = Object.entries(contract.components.schemas)
  .filter(([key]) => key === "ReviewLocation" || key === "ResourceStatusHistoryRow" || key.startsWith("Incident") ||
    Object.keys(operations).some((operation) => key.startsWith(operation)));
const output = "// Generated from contracts/openapi.yaml\n"
  + "export const identityPaths = " + JSON.stringify(operations) + " as const;\n"
  + schemas.map(([key, schema]) => `export type ${key.replace("-", "")} = ${type(schema)};\n`).join("");
writeFileSync(new URL("../src/features/identity/contract.generated.ts", import.meta.url), output);
