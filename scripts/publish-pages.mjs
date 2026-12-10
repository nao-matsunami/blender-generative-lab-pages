import { promises as fs } from "node:fs";
import path from "node:path";
import { spawn } from "node:child_process";
import { Buffer } from "node:buffer";
import { fileURLToPath } from "node:url";

const scriptDir = path.dirname(fileURLToPath(import.meta.url));
const sourceDir = path.resolve(scriptDir, "..");
const targetDir = path.join(sourceDir, "pages-work");
const repo = "nao-matsunami/blender-generative-lab-pages";
const excluded = new Set([".git", ".DS_Store", "__pycache__", "node_modules", "pages-work", "renders", "exports", "blender-jobs", "character-3d-trial-2026-11-02"]);

async function pathExists(targetPath) {
  try {
    await fs.access(targetPath);
    return true;
  } catch {
    return false;
  }
}

async function ensureDir(targetPath) {
  await fs.mkdir(targetPath, { recursive: true });
}

async function copyRecursive(from, to) {
  if (from.endsWith(".blend1")) return;
  if (path.dirname(from) === path.join(sourceDir, "outputs") && !from.endsWith(".html")) return;
  const stat = await fs.lstat(from);
  if (stat.isDirectory()) {
    await ensureDir(to);
    const entries = await fs.readdir(from, { withFileTypes: true });
    for (const entry of entries) {
      if (excluded.has(entry.name)) continue;
      await copyRecursive(path.join(from, entry.name), path.join(to, entry.name));
    }
    return;
  }
  await ensureDir(path.dirname(to));
  await fs.copyFile(from, to);
}

async function emptyTargetDir(targetPath) {
  const entries = await fs.readdir(targetPath, { withFileTypes: true });
  for (const entry of entries) {
    if ([".git", "exports", "renders"].includes(entry.name)) continue;
    await fs.rm(path.join(targetPath, entry.name), { recursive: true, force: true });
  }
}

async function copyLatestGeneratedAssets() {
  const reportFiles = (await fs.readdir(path.join(sourceDir, "reports")))
    .filter((file) => /^\d{4}-\d{2}-\d{2}\.json$/.test(file))
    .sort()
    .reverse();
  const latestDate = reportFiles[0]?.slice(0, 10);
  if (!latestDate) return;

  const outputFiles = (await fs.readdir(path.join(sourceDir, "outputs")))
    .filter((file) => file.startsWith(`${latestDate}_`) && file.endsWith(".html"));
  for (const outputFile of outputFiles) {
    const slug = outputFile.slice(11, -5);
    const assets = [
      ["exports", "glb", `${slug}.glb`],
      ["exports", "stl", `${slug}.stl`],
      ["renders", `${slug}.png`],
      ["renders", `${slug}-preview.png`],
    ];
    for (const parts of assets) {
      const sourcePath = path.join(sourceDir, ...parts);
      if (await pathExists(sourcePath)) {
        await copyRecursive(sourcePath, path.join(targetDir, ...parts));
      }
    }
  }
}

function run(command, args, cwd, stdio = "inherit") {
  return new Promise((resolve, reject) => {
    const child = spawn(command, args, { cwd, stdio });
    child.on("error", reject);
    child.on("exit", (code) => {
      if (code === 0) resolve();
      else reject(new Error(`${command} failed with code ${code}`));
    });
  });
}

function runCapture(command, args, cwd) {
  return new Promise((resolve, reject) => {
    let stdout = "";
    let stderr = "";
    const child = spawn(command, args, { cwd, stdio: ["ignore", "pipe", "pipe"] });
    child.stdout.on("data", (chunk) => {
      stdout += chunk.toString();
    });
    child.stderr.on("data", (chunk) => {
      stderr += chunk.toString();
    });
    child.on("error", reject);
    child.on("exit", (code) => {
      if (code === 0) resolve(stdout.trim());
      else reject(new Error(stderr.trim() || `${command} failed with code ${code}`));
    });
  });
}

async function ensurePublishRepo() {
  const hasGit = await pathExists(path.join(targetDir, ".git"));
  if (!hasGit) {
    await ensureDir(targetDir);
    await run("git", ["init", "-b", "main"], targetDir);
  }

  const remotes = await runCapture("git", ["remote"], targetDir);
  if (!remotes.split("\n").includes("origin")) {
    await run("git", ["remote", "add", "origin", `https://github.com/${repo}.git`], targetDir);
  }

  await run("git", ["fetch", "origin", "main"], targetDir).catch(() => {});
  const hasCommit = await runCapture("git", ["rev-parse", "--verify", "HEAD"], targetDir)
    .then(() => true)
    .catch(() => false);

  if (hasCommit) {
    await run("git", ["checkout", "main"], targetDir);
    await run("git", ["pull", "--ff-only", "origin", "main"], targetDir).catch(() => {});
  }
}

async function copyProject() {
  await ensurePublishRepo();
  await emptyTargetDir(targetDir);
  const entries = await fs.readdir(sourceDir, { withFileTypes: true });
  for (const entry of entries) {
    if (excluded.has(entry.name)) continue;
    await copyRecursive(path.join(sourceDir, entry.name), path.join(targetDir, entry.name));
  }
  await copyLatestGeneratedAssets();
}

async function main() {
  const targetDate = process.env.PUBLISH_ONLY_DATE;
  const outputList = process.env.PUBLISH_ONLY_OUTPUTS;
  if (targetDate && outputList) throw new Error("Choose one targeted publish mode");
  if (outputList) {
    const files = [...new Set(outputList.split(",").map((file) => file.trim()).filter(Boolean))];
    if (!files.length || files.some((file) => !/^\d{4}-\d{2}-\d{2}_[a-z0-9-]+\.html$/.test(file))) {
      throw new Error("Invalid PUBLISH_ONLY_OUTPUTS list");
    }
    await ensurePublishRepo();
    const paths = files.map((file) => `outputs/${file}`);
    for (const relative of paths) await copyRecursive(path.join(sourceDir, relative), path.join(targetDir, relative));
    await run("git", ["add", "--", ...paths], targetDir);
  } else if (targetDate) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(targetDate)) throw new Error("Invalid PUBLISH_ONLY_DATE");
    await ensurePublishRepo();
    const slugs = (await fs.readdir(path.join(sourceDir, "outputs")))
      .filter((file) => file.startsWith(`${targetDate}_`) && file.endsWith(".html"))
      .map((file) => file.slice(11, -5));
    const paths = ["index.html", `days/${targetDate}.html`, `reports/${targetDate}.json`];
    for (const slug of slugs) paths.push(
      `outputs/${targetDate}_${slug}.html`,
      `exports/glb/${slug}.glb`, `exports/stl/${slug}.stl`,
      `renders/${slug}.png`, `renders/${slug}-preview.png`,
      `offline/generate_${slug.replaceAll("-", "_")}.py`,
      `designs/lanterns/${targetDate}/${slug}.blend`,
      `designs/lanterns/${targetDate}/audit.json`,
    );
    for (const relative of paths) await copyRecursive(path.join(sourceDir, relative), path.join(targetDir, relative));
    await run("git", ["add", "--", ...paths], targetDir);
  } else {
    await copyProject();
    await run("git", ["add", "."], targetDir);
  }
  let hasChanges = true;
  try {
    await run("git", ["diff", "--cached", "--quiet"], targetDir, "ignore");
    hasChanges = false;
  } catch {
    // Changes are staged.
  }
  if (hasChanges) {
    const stamp = new Date().toISOString().slice(0, 16).replace("T", " ");
    await run("git", ["commit", "-m", `Publish Blender Generative Lab ${stamp}`], targetDir);
  } else {
    console.log("No new file changes; checking for an unpublished commit.");
  }
  let token = null;
  try {
    token = await runCapture("gh", ["auth", "token"], targetDir);
  } catch {
    console.log("GitHub CLI token unavailable; using the configured Git credential helper.");
  }
  if (token) {
    const basic = Buffer.from(`x-access-token:${token}`).toString("base64");
    const gitPushArgs = ["-c", `http.https://github.com/.extraheader=AUTHORIZATION: basic ${basic}`];
    await run("git", [...gitPushArgs, "push", "-u", "origin", "main"], targetDir);
  } else {
    await run("git", ["push", "-u", "origin", "main"], targetDir);
  }
}

main().catch((error) => {
  console.error(error.message);
  process.exitCode = 1;
});
