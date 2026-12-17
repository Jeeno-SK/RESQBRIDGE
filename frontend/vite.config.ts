import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

const proxy = {
  "/api/v1": {
    target: process.env.RESQ_API_UPSTREAM ?? "http://127.0.0.1:8000",
    // Django validates the browser's Origin against the incoming Host.
    changeOrigin: false,
  },
};
export default defineConfig({ plugins: [react()], server: { proxy }, preview: { proxy } });
