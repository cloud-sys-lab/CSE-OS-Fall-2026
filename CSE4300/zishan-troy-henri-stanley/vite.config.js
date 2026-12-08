import { execFile } from "node:child_process";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Dev-server backend: POST /api/simulate passes the request body to the C++
// simulator (./sim --json) and returns the JSON it prints.
const simulator = {
  name: "simulator",
  configureServer(server) {
    server.middlewares.use("/api/simulate", (req, res) => {
      const send = (status, body) => {
        res.statusCode = status;
        res.setHeader("Content-Type", "application/json");
        res.end(body);
      };
      const fail = (status, error) => send(status, JSON.stringify({ error }));

      if (req.method !== "POST") return fail(405, "Use POST");

      const child = execFile(
        "./sim",
        ["--json"],
        { cwd: server.config.root, timeout: 5000 },
        (err, stdout) => {
          if (!err) return send(200, stdout);
          if (err.code === "ENOENT") return fail(500, "Simulator not built: compile ./sim first");
          if (err.code === 1) return fail(400, "Invalid workload");
          fail(500, "Simulation failed");
        },
      );
      child.stdin.on("error", () => {}); // sim may exit before reading all of its input
      req.pipe(child.stdin);
    });
  },
};

export default defineConfig({
  plugins: [react(), simulator],
});
