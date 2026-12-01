import { Plugin } from "@opencode/plugin"
import { spawn } from "node:child_process"
import { resolve } from "node:path"

const TIMEOUT_MS = 30_000

interface SlopResult {
  stdout: string
  stderr: string
  exitCode: number | null
}

export default Plugin.define({
  id: "run-slop",
  async setup(ctx) {
    const root = ctx.location.project.canonical

    await ctx.tool.transform((editor) => {
      editor.add({
        name: "run_slop",
        description: `Run a SlopLang (.slop) file with Sloperator and return its stdout, stderr, and exitCode as JSON. Runs time out after ${TIMEOUT_MS / 1000} seconds.`,
        input: {
          type: "object",
          properties: {
            path: {
              type: "string",
              description: "Path to the .slop file, relative to the project root or absolute.",
            },
          },
          required: ["path"],
          additionalProperties: false,
        },
        // List the tool directly in the model's tool list instead of only exposing
        // it through Code Mode's execute catalog.
        options: { codemode: false },
        execute: async (input) => {
          const file = resolve(root, (input as { path: string }).path)
          const result = await runSlop(root, file)
          return { content: JSON.stringify(result) }
        },
      })
    })
  },
})

function runSlop(cwd: string, file: string): Promise<SlopResult> {
  return new Promise((resolvePromise) => {
    // Run uv in its own process group so a timeout can kill the whole tree (uv -> python).
    const child = spawn("uv", ["run", "--no-active", "sloperator.py", file], {
      cwd,
      detached: true,
    })
    let stdout = ""
    let stderr = ""
    let timedOut = false

    const timer = setTimeout(() => {
      timedOut = true
      try {
        process.kill(-(child.pid as number), "SIGTERM")
      } catch {
        child.kill("SIGTERM")
      }
    }, TIMEOUT_MS)

    child.stdout.on("data", (chunk: Buffer) => {
      stdout += chunk
    })
    child.stderr.on("data", (chunk: Buffer) => {
      stderr += chunk
    })
    child.on("error", (error: Error) => {
      clearTimeout(timer)
      resolvePromise({ stdout, stderr: stderr + error.message, exitCode: null })
    })
    child.on("close", (code: number | null) => {
      clearTimeout(timer)
      if (timedOut) {
        stderr += `\ntimed out after ${TIMEOUT_MS / 1000}s, process killed`
      }
      resolvePromise({ stdout, stderr, exitCode: code })
    })
  })
}
