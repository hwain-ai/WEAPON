import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, relative } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(dirname(fileURLToPath(import.meta.url)));
const failures = [];

function check(condition, message) {
  if (!condition) failures.push(message);
}

function readJson(path) {
  try {
    return JSON.parse(readFileSync(path, "utf8"));
  } catch (error) {
    failures.push(`${relative(root, path)} JSON 파싱 실패: ${error.message}`);
    return {};
  }
}

function walk(dir) {
  const out = [];
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    if (name === ".git" || name === "node_modules" || name === ".claude") continue;
    if (statSync(path).isDirectory()) out.push(...walk(path));
    else out.push(path);
  }
  return out;
}

const pkg = readJson(join(root, "package.json"));
const claude = readJson(join(root, ".claude-plugin", "plugin.json"));
const codex = readJson(join(root, ".codex-plugin", "plugin.json"));
const hooks = readJson(join(root, "hooks", "hooks.json"));
const codexHooks = readJson(join(root, "hooks", "hooks-codex.json"));

for (const [label, manifest] of [
  ["package.json", pkg],
  [".claude-plugin/plugin.json", claude],
  [".codex-plugin/plugin.json", codex],
]) {
  check(manifest.name === "weapon", `${label} name은 weapon이어야 합니다.`);
  if (manifest.repository) {
    check(
      manifest.repository === "https://github.com/immortal0900/weapon",
      `${label} repository가 weapon repo를 가리켜야 합니다.`
    );
  }
  if (manifest.homepage) {
    check(
      manifest.homepage === "https://github.com/immortal0900/weapon",
      `${label} homepage가 weapon repo를 가리켜야 합니다.`
    );
  }
}

check(codex.skills === "./skills/", "Codex manifest skills 경로가 ./skills/여야 합니다.");
check(codex.hooks === "./hooks/hooks-codex.json", "Codex manifest hooks 경로가 ./hooks/hooks-codex.json이어야 합니다.");
check(existsSync(join(root, codex.skills ?? "")), "Codex manifest의 skills 경로가 존재해야 합니다.");
check(existsSync(join(root, codex.hooks ?? "")), "Codex manifest의 hooks 경로가 존재해야 합니다.");
check(!hooks.hooks?.SessionStart, "Claude hooks.json에 SessionStart가 없어야 합니다. bootstrap은 /using-weapon으로만 진입합니다.");
check(!codexHooks.hooks?.SessionStart, "Codex hooks-codex.json에 SessionStart가 없어야 합니다. bootstrap은 $using-weapon으로만 진입합니다.");

const requiredSkills = [
  "using-weapon",
  "brainstorming",
  "prd-spec",
  "executing-plans",
  "fast-tasks",
  "finishing-a-development-branch",
  "requesting-code-review",
  "test-driven-development",
  "grill-me",
  "worktree-merge-back",
  "wave-subagent-execution",
  "subagent-driven-development",
  "verification-before-completion",
  "ralph-loop",
  "ralph-worktree-wave",
];

for (const skill of requiredSkills) {
  check(existsSync(join(root, "skills", skill, "SKILL.md")), `필수 skill 누락: ${skill}`);
}

for (const name of readdirSync(join(root, "skills"))) {
  if (existsSync(join(root, "skills", name, "SKILL.md"))) {
    check(requiredSkills.includes(name), `배포 목록과 일치하지 않는 skill: ${name}`);
  }
}

const requiredCommands = [
  "using-weapon",
  "brainstorm",
  "prd-spec",
  "execute-plan",
  "fast-tasks",
  "worktree-merge-back",
  "grill-me",
  "ralph-loop",
  "ralph-worktree-wave",
  "ralph-status",
  "cancel-ralph",
];

for (const command of requiredCommands) {
  check(existsSync(join(root, "commands", `${command}.md`)), `필수 command 누락: /${command}`);
}

const requiredDocs = [
  "docs/install.md",
  "docs/concepts.md",
  "docs/usage.md",
  "docs/ralph-loop.md",
  "docs/ralph-worktree-wave.md",
  "docs/redeploy.md",
];

for (const doc of requiredDocs) {
  check(existsSync(join(root, doc)), `필수 문서 누락: ${doc}`);
}

const usageLinkChecks = [
  ["README.md", "docs/usage.md"],
  ["README.md", "docs/ralph-loop.md"],
  ["README.md", "docs/ralph-worktree-wave.md"],
  ["README.md", "docs/redeploy.md"],
  ["docs/install.md", "usage.md"],
  ["docs/install.md", "redeploy.md"],
  ["docs/concepts.md", "usage.md"],
  ["docs/concepts.md", "ralph-loop.md"],
  ["docs/concepts.md", "ralph-worktree-wave.md"],
  ["docs/usage.md", "ralph-loop.md"],
  ["docs/usage.md", "ralph-worktree-wave.md"],
  ["docs/usage.md", "redeploy.md"],
  ["docs/ralph-loop.md", "ralph-worktree-wave.md"],
  ["docs/ralph-worktree-wave.md", "ralph-loop.md"],
  ["docs/ralph-worktree-wave.md", "usage.md"],
  ["docs/redeploy.md", "usage.md"],
];

for (const [doc, link] of usageLinkChecks) {
  const text = existsSync(join(root, doc)) ? readFileSync(join(root, doc), "utf8") : "";
  check(text.includes(`](${link})`), `${doc}에서 ${link} 사용 가이드를 링크해야 합니다.`);
}

const requiredScripts = [
  "scripts/ralph_loop_state.py",
  "scripts/test_ralph_loop_state.py",
  "scripts/ralph_worktree_wave_state.py",
  "scripts/test_ralph_worktree_wave_state.py",
];

for (const script of requiredScripts) {
  check(existsSync(join(root, script)), `필수 script 누락: ${script}`);
}

const gitignore = readFileSync(join(root, ".gitignore"), "utf8");
for (const ignoredState of [
  ".codex/ralph-loop.local.json",
  ".codex/ralph-loop-report.md",
  ".codex/ralph-worktree-wave.local.json",
  ".codex/ralph-worktree-wave-report.md",
]) {
  check(gitignore.includes(ignoredState), `.gitignore에 local state ignore가 필요합니다: ${ignoredState}`);
}

const allTextFiles = walk(root).filter((path) =>
  [".md", ".json", ".mjs", ".js", ".txt", ".svg"].some((ext) => path.endsWith(ext))
);

const markdownFiles = allTextFiles.filter((path) => path.endsWith(".md"));

const forbidden = [
  "https://github.com/obra/superpowers",
  "https://github.com/LonerStayle/js-super",
  "superpowers:using-superpowers",
  "using-superpowers",
  "js-super-sub-driven",
];

for (const path of allTextFiles) {
  const rel = relative(root, path).replaceAll("\\", "/");
  if (rel === "scripts/validate-plugin.mjs" || rel === "NOTICE.md") continue;
  if (rel.startsWith("docs/parallel-context/")) continue;
  const text = readFileSync(path, "utf8");
  for (const token of forbidden) {
    check(!text.includes(token), `${relative(root, path)}에 금지 문자열이 남아 있습니다: ${token}`);
  }
}

for (const path of markdownFiles) {
  const text = readFileSync(path, "utf8");
  const dir = dirname(path);
  if (!relative(root, path).replaceAll("\\", "/").startsWith("docs/parallel-context/")) {
    for (const [, name] of text.matchAll(/\bweapon:([a-z][a-z0-9-]*)/g)) {
      check(requiredSkills.includes(name), `${relative(root, path)}의 skill 참조가 없습니다: weapon:${name}`);
    }
  }
  const links = text.matchAll(/\[[^\]]+\]\(([^)]+\.md)(#[^)]+)?\)/g);
  for (const match of links) {
    const target = match[1];
    if (/^[a-z]+:\/\//i.test(target) || target.startsWith("mailto:")) continue;
    check(
      existsSync(join(dir, target)),
      `${relative(root, path)}의 markdown 링크 대상이 없습니다: ${target}`
    );
  }
}

const codexToolsPath = join(root, "skills", "using-weapon", "references", "codex-tools.md");
if (existsSync(codexToolsPath)) {
  const codexTools = readFileSync(codexToolsPath, "utf8");
  check(codexTools.includes("wait_agent"), "Codex tool mapping에는 wait_agent가 있어야 합니다.");
  check(!codexTools.includes("| `wait` |"), "Codex tool mapping에 낡은 wait 매핑이 남아 있습니다.");
}

// SessionStart 자동 주입은 비활성화했고 bootstrap은 /using-weapon으로만 진입한다.
// 아래 script들은 실행되지 않지만, 나중에 hook을 다시 붙일 때 재작성 비용이 크므로 보존한다.
const preservedHookScripts = [
  "hooks/run-hook.cmd",
  "hooks/session-start",
  "hooks/session-start-codex",
];

for (const script of preservedHookScripts) {
  check(existsSync(join(root, script)), `보존 대상 hook script 누락: ${script}`);
}

if (failures.length > 0) {
  console.error("검증 실패:");
  for (const failure of failures) console.error(`- ${failure}`);
  process.exit(1);
}

console.log("검증 통과: manifest, hooks, skills, commands, branding");
