import { readFileSync } from "node:fs";
import { defineConfig, type ProxyOptions } from "vite";
import react from "@vitejs/plugin-react";
import { notice } from "./src/features/guidance/notice";

const certificate = process.env.RESQ_WEB_TLS_CERT;
const key = process.env.RESQ_WEB_TLS_KEY;
if (Boolean(certificate) !== Boolean(key)) throw new Error("Configure both TLS files.");
const https = certificate && key ? { cert: readFileSync(certificate), key: readFileSync(key) } : undefined;

const proxy = {
  "/api/v1": {
    target: process.env.RESQ_API_UPSTREAM ?? "http://127.0.0.1:8000",
    // Django validates the browser's Origin against the incoming Host.
    changeOrigin: false,
    configure(proxy) {
      proxy.on("proxyReq", (outgoing, request) => {
        outgoing.setHeader("X-Forwarded-Proto", "encrypted" in request.socket && request.socket.encrypted ? "https" : "http");
        // This ingress owns the source header. Discard client-supplied forwarding.
        if (request.socket.remoteAddress) {
          outgoing.setHeader("X-Forwarded-For", request.socket.remoteAddress);
        } else {
          outgoing.removeHeader("X-Forwarded-For");
        }
      });
    },
  },
} satisfies Record<string, ProxyOptions>;
export default defineConfig({
  plugins: [react(), {
    name: "m05-public-shell",
    generateBundle(_options, bundle) {
      if (!["m05", "stage3"].includes(process.env.VITE_RESQ_RELEASE_PROFILE ?? "")) return;
      const version = JSON.stringify(Object.keys(bundle));
      const worker = readFileSync(new URL("./src/features/offline-sync/offline-shell.js", import.meta.url), "utf8");
      this.emitFile({ type: "asset", fileName: "offline-shell.js", source: `// ${version}\n${worker}` });
    },
  }, {
    name: "m10-offline-notices",
    generateBundle() {
      if (!["m10", "stage3"].includes(process.env.VITE_RESQ_RELEASE_PROFILE ?? "")) return;
      const sections = Object.entries(notice).map(([language, text]) =>
        `<section lang="${language}"><h1>${text.title}</h1><p>${text.limitation}</p><p>${text.emergency}</p><p>${text.offline}</p></section>`);
      const html = `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>RESQBRIDGE</title><main>${sections.join("")}</main></html>`;
      const worker = readFileSync(new URL("./src/features/guidance/worker.js", import.meta.url), "utf8");
      this.emitFile({ type: "asset", fileName: "guidance/offline.html", source: html });
      this.emitFile({ type: "asset", fileName: "guidance/sw.js", source: `// ${JSON.stringify(notice)}\n${worker}` });
    },
  }],
  server: { proxy, https }, preview: { proxy, https },
});
