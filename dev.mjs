import { spawn } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";

const rootDir = path.dirname(fileURLToPath(import.meta.url));
const backendDir = path.join(rootDir, "backend");
const frontendDir = path.join(rootDir, "frontend");

const uvicornBin =
  process.platform === "win32"
    ? path.join(backendDir, ".venv", "Scripts", "uvicorn.exe")
    : path.join(backendDir, ".venv", "bin", "uvicorn");

const npmCmd = process.platform === "win32" ? "npm.cmd" : "npm";

function startProcess(name, cmd, args, cwd) {
  const child = spawn(cmd, args, { cwd, stdio: "inherit", shell: process.platform === "win32" });
  child.on("exit", (code) => {
    if (code !== null && code !== 0) {
      console.error(`[${name}] exited with code ${code}`);
    }
  });
  return child;
}

console.log("Starting Viewmore Backend (http://localhost:8000) and Frontend (http://localhost:3000)...");

const backend = startProcess("backend", uvicornBin, ["app.main:app", "--reload", "--port", "8000"], backendDir);
const frontend = startProcess("frontend", npmCmd, ["run", "dev"], frontendDir);

function shutdown() {
  backend.kill();
  frontend.kill();
  process.exit(0);
}

process.on("SIGINT", shutdown);
process.on("SIGTERM", shutdown);
