import { defineConfig, type ProxyOptions } from "vite";
import react from "@vitejs/plugin-react";

const proxy = {
  "/api/v1": {
    target: process.env.RESQ_API_UPSTREAM ?? "http://127.0.0.1:8000",
    // Django validates the browser's Origin against the incoming Host.
    changeOrigin: false,
    configure(proxy) {
      proxy.on("proxyReq", (outgoing, request) => {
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
export default defineConfig({ plugins: [react()], server: { proxy }, preview: { proxy } });
