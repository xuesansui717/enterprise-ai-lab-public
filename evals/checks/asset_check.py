#!/usr/bin/env python3
"""Enterprise AI Lab 资产治理检查。

确定性检查，可作为 Codex Hook、CI 或每周资产审查的入口。
用法：python3 evals/checks/asset_check.py
退出码：0 通过（可有警告），1 存在错误。
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]

REQUIRED_PATHS = [
    "AGENTS.md", "README.md", "pyproject.toml", ".gitignore", ".env.example",
    "context", "research", "capabilities", "shared", "evals", "workspace",
    ".codex/config.toml", ".agents/skills", "registry/INDEX.md",
]
OBSOLETE_TOP_LEVEL = [
    "data", "business", "experiments", "feedback", "reports", "tests",
    "tools", "mcp", "workflows", "apps", "jobs", "infrastructure", "skills",
]
VALID_STATUSES = {
    "planned", "incubating", "validated", "deployed", "production-verified",
    "deprecated",
}
VALID_OPPORTUNITY_STATUSES = {
    "proposed", "validating", "experimenting", "delivered", "paused", "rejected",
}
SECRET_PATTERNS = [
    (re.compile(r"postgres(?:ql)?://[^/\s:]+:[^@\s]+@"), "含密码的数据库连接串"),
    (re.compile(r"sk-[A-Za-z0-9]{20,}"), "疑似 OpenAI API Key"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "疑似 AWS Access Key"),
    (re.compile(r"-----BEGIN (?:RSA |EC )?PRIVATE KEY-----"), "私钥内容"),
    (re.compile(r"(?i)app_secret\s*=\s*['\"][A-Za-z0-9]{16,}['\"]"), "疑似应用密钥"),
]
SCAN_SUFFIXES = {".md", ".py", ".sql", ".toml", ".yml", ".yaml", ".json", ".txt", ".sh"}
SKIP_PARTS = {".git", ".venv", "venv", "node_modules", "workspace", "__pycache__", ".pytest_cache"}

errors: list[str] = []
warnings: list[str] = []


def error(message: str) -> None:
    errors.append(message)


def warn(message: str) -> None:
    warnings.append(message)


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def check_required_paths() -> None:
    for item in REQUIRED_PATHS:
        if not (ROOT / item).exists():
            error(f"缺少必需路径: {item}")
    for item in OBSOLETE_TOP_LEVEL:
        if (ROOT / item).exists():
            error(f"存在已收敛的旧目录: {item}（应迁移到六大模块）")


def check_agents_size() -> None:
    path = ROOT / "AGENTS.md"
    if not path.exists():
        return
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) > 100:
        error(f"AGENTS.md 超过 100 行: {len(lines)}")
    else:
        warn(f"AGENTS.md 行数: {len(lines)}（上限 100）")


def check_skills() -> None:
    skills_dir = ROOT / ".agents/skills"
    if not skills_dir.exists():
        return
    skills = sorted(p for p in skills_dir.iterdir() if p.is_dir())
    names = []
    for skill in skills:
        skill_file = skill / "SKILL.md"
        if not skill_file.exists():
            error(f"技能 {skill.name} 缺少 SKILL.md")
            continue
        text = skill_file.read_text(encoding="utf-8")
        if not text.startswith("---"):
            error(f"技能 {skill.name} 缺少 YAML frontmatter")
            continue
        end = text.find("\n---", 3)
        if end == -1:
            error(f"技能 {skill.name} frontmatter 未闭合")
            continue
        meta = yaml.safe_load(text[3:end]) or {}
        for field in ("name", "description"):
            if not meta.get(field):
                error(f"技能 {skill.name} 缺少 {field}")
        names.append(meta.get("name") or skill.name)
    if len(skills) > 5:
        error(f"项目技能超过 5 个: {len(skills)}（{', '.join(names)}）")
    expected = {
        "company-data", "business-discovery", "business-experiment",
        "capability-publish", "asset-maintenance",
    }
    missing = expected - set(names)
    if missing:
        warn(f"首批技能未齐全: {', '.join(sorted(missing))}")


def check_registry() -> None:
    registry = ROOT / "registry"
    if not registry.exists():
        return
    ids: list[str] = []
    for path in sorted(registry.glob("*.yml")):
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or []
        except yaml.YAMLError as exc:
            error(f"{rel(path)} YAML 解析失败: {exc}")
            continue
        if not isinstance(data, list):
            error(f"{rel(path)} 必须是 YAML 列表")
            continue
        for item in data:
            if not isinstance(item, dict):
                error(f"{rel(path)} 存在非对象条目")
                continue
            item_id = item.get("id")
            if not item_id:
                error(f"{rel(path)} 存在缺少 id 的条目")
                continue
            ids.append(str(item_id))
            for field in ("name", "owner", "status", "location"):
                if field not in item:
                    warn(f"{rel(path)} 条目 {item_id} 缺少字段 {field}")
            status = item.get("status")
            if status and status not in VALID_STATUSES:
                error(f"{rel(path)} 条目 {item_id} 状态非法: {status}")
            location = str(item.get("location", ""))
            if location.startswith(("context/", "research/", "capabilities/", "shared/", "evals/", ".agents/", ".codex/", "docs/", "registry/")):
                local = location.split("（")[0].strip()
                if not (ROOT / local).exists():
                    error(f"{rel(path)} 条目 {item_id} 本地路径不存在: {local}")
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    if duplicates:
        error(f"registry id 重复: {', '.join(duplicates)}")


def check_opportunities() -> None:
    path = ROOT / "research/opportunities.yaml"
    if not path.exists():
        return
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    except yaml.YAMLError as exc:
        error(f"opportunities.yaml 解析失败: {exc}")
        return
    if not isinstance(data, list):
        error("opportunities.yaml 必须是列表")
        return
    ids = []
    for item in data:
        if not isinstance(item, dict):
            error("opportunities.yaml 存在非对象条目")
            continue
        item_id = item.get("id")
        if not item_id:
            error("机会条目缺少 id")
            continue
        ids.append(item_id)
        for field in ("title", "business_question", "hypothesis", "status", "acceptance", "stop_condition"):
            if not item.get(field):
                error(f"机会 {item_id} 缺少字段 {field}")
        status = item.get("status")
        if status not in VALID_OPPORTUNITY_STATUSES:
            error(f"机会 {item_id} 状态非法: {status}")
        if item.get("evidence_level") == "none" and status in {"experimenting", "delivered"}:
            error(f"机会 {item_id} 无证据却处于 {status}")
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    if duplicates:
        error(f"机会 id 重复: {', '.join(duplicates)}")


def check_workspace_tracking() -> None:
    if not (ROOT / ".git").exists():
        return
    try:
        result = subprocess.run(
            ["git", "ls-files", "workspace"],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )
    except OSError:
        return
    tracked = [line for line in result.stdout.splitlines() if line.strip() and not line.endswith(".gitkeep")]
    if tracked:
        error(f"workspace 存在被 Git 跟踪的文件: {', '.join(tracked[:5])}")


def check_secrets() -> None:
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix not in SCAN_SUFFIXES:
            continue
        if any(part in SKIP_PARTS for part in path.parts):
            continue
        if path.name.startswith(".env") and path.name != ".env.example":
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for pattern, label in SECRET_PATTERNS:
            if pattern.search(text):
                error(f"{rel(path)} 疑似包含{label}")


def check_env_example() -> None:
    path = ROOT / ".env.example"
    if path.exists() and "PGPASSWORD=" in path.read_text(encoding="utf-8"):
        return
    warn(".env.example 未包含 PGPASSWORD 占位说明")


def main() -> int:
    check_required_paths()
    check_agents_size()
    check_skills()
    check_registry()
    check_opportunities()
    check_workspace_tracking()
    check_secrets()
    check_env_example()

    for item in warnings:
        print(f"WARN  {item}")
    for item in errors:
        print(f"ERROR {item}")
    if errors:
        print(f"\n检查失败: {len(errors)} 个错误, {len(warnings)} 个警告")
        return 1
    print(f"\n检查通过: 0 个错误, {len(warnings)} 个警告")
    return 0


if __name__ == "__main__":
    sys.exit(main())
