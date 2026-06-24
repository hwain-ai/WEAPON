import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, relative } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(dirname(fileURLToPath(import.meta.url)));
const failures = [];

function walk(dir) {
  const out = [];
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    if (name === ".git" || name === "node_modules") continue;
    if (statSync(path).isDirectory()) out.push(...walk(path));
    else out.push(path);
  }
  return out;
}

function rel(path) {
  return relative(root, path).replaceAll("\\", "/");
}

function isTargetMarkdown(path) {
  const r = rel(path);
  if (!r.endsWith(".md")) return false;
  if (r === "README.md" || r === "NOTICE.md") return true;
  if (r.startsWith("docs/")) return true;
  if (r.startsWith("commands/")) return true;
  if (r.startsWith("skills/")) return true;
  return false;
}

function hasHangul(text) {
  return /[가-힣]/.test(text);
}

function isAllowedEnglishHeading(line) {
  const text = line.replace(/^#+\s*/, "").trim();
  if (text === "Weapon") return true;
  if (text === "Claude Code") return true;
  if (text === "Codex") return true;
  if (text.startsWith("/")) return true;
  if (/^`\/[^`]+`$/.test(text)) return true;
  if (/^Task \d+:/.test(text)) return true;
  return false;
}

const englishInstructionPatterns = [
  /\bUse when\b/,
  /\bWhen to Use\b/,
  /\bHow to\b/,
  /\bWhat to Check\b/,
  /\bYou are\b/,
  /\bYou must\b/,
  /\bDo not\b/,
  /\bDon't\b/,
  /\bNEVER\b/,
  /\bALWAYS\b/,
  /\bThe Process\b/,
  /\bOverview\b/,
  /\bCommon Mistakes\b/,
  /\bRed Flags\b/,
  /\bThe Bottom Line\b/,
];

const files = walk(root).filter(isTargetMarkdown);

for (const path of files) {
  const lines = readFileSync(path, "utf8").split(/\r?\n/);
  let inFence = false;
  let inFrontmatter = false;

  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i];
    const trimmed = line.trim();

    if (i === 0 && trimmed === "---") {
      inFrontmatter = true;
      continue;
    }
    if (inFrontmatter && trimmed === "---") {
      inFrontmatter = false;
      continue;
    }
    if (trimmed.startsWith("```")) {
      inFence = !inFence;
      continue;
    }
    if (inFence || trimmed === "" || trimmed.startsWith("|")) continue;

    if (/^#{1,6}\s+/.test(trimmed) && !hasHangul(trimmed) && !isAllowedEnglishHeading(trimmed)) {
      failures.push(`${rel(path)}:${i + 1} 영어 제목을 한국어로 바꾸세요: ${trimmed}`);
    }

    if (!inFrontmatter && !hasHangul(trimmed)) {
      for (const pattern of englishInstructionPatterns) {
        if (pattern.test(trimmed)) {
          failures.push(`${rel(path)}:${i + 1} 영어 지시문을 한국어로 바꾸세요: ${trimmed}`);
          break;
        }
      }
    }
  }
}

if (failures.length > 0) {
  console.error("한국어 문서 검증 실패:");
  for (const failure of failures) console.error(`- ${failure}`);
  process.exit(1);
}

console.log(`한국어 문서 검증 통과: ${files.length}개 markdown 확인`);
