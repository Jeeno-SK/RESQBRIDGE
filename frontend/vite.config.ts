import { readFileSync } from "node:fs";
import { defineConfig, type ProxyOptions } from "vite";
import react from "@vitejs/plugin-react";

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
export default defineConfig({ plugins: [react()], server: { proxy, https }, preview: { proxy, https } });
