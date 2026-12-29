"""Backup-first installer for Academic MCPs (YOKTez, DergiPark, TUIK, PaperSearch, Consensus, Exa)
and the atma-ziya academic verification SKILL across Google Antigravity and Claude Code.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

SKILL_NAME = "atma-ziya"

REMOTE_MCPS = {
    "consensus": {"serverUrl": "https://mcp.consensus.app/mcp"},
    "exa": {"serverUrl": "https://mcp.exa.ai/mcp"},
}

PYTHON_MCPS = {
    "yoktez-mcp": {"pip": "yoktez-mcp", "bin": "yoktez-mcp", "args": []},
    "dergipark-mcp": {"pip": "dergipark-mcp", "bin": "dergipark-mcp", "args": []},
    "tuik-mcp": {"pip": "tuik-sdmx-mcp", "bin": "tuik-sdmx-mcp", "args": ["serve"]},
    "paper-search-mcp": {"pip": "paper-search-mcp", "bin": "paper-search-mcp", "args": []},
}


def _home(override: Optional[Path] = None) -> Path:
    return override if override is not None else Path.home()


def _bin_path(venv_dir: Path, exe: str) -> Path:
    if os.name == "nt":
        return venv_dir / "Scripts" / f"{exe}.exe"
    return venv_dir / "bin" / exe


def _backup(path: Path, backup_dir: Path, home: Path) -> None:
    if not path.is_file():
        return
    rel = path.relative_to(home)
    dst = backup_dir / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, dst)


def _install_pip_mcp(venv_root: Path, name: str, spec: dict) -> Optional[dict]:
    vdir = venv_root / name
    py = _bin_path(vdir, "python")
    if not py.exists():
        r = subprocess.run([sys.executable, "-m", "venv", str(vdir)], capture_output=True, text=True)
        if r.returncode != 0:
            return None
    r2 = subprocess.run(
        [str(py), "-m", "pip", "install", "-q", "--upgrade", spec["pip"]],
        capture_output=True,
        text=True,
    )
    exe = _bin_path(vdir, spec["bin"])
    if r2.returncode != 0 or not exe.exists():
        return None
    return {"command": str(exe), "args": spec.get("args", [])}


def install_kit(
    antigravity: bool = True,
    claude: bool = True,
    pip_mcps: bool = False,
    home_override: Optional[Path] = None,
) -> dict[str, object]:
    """Install academic verification skill + MCP configs safely with automatic backup."""
    home = _home(home_override)
    repo_root = Path(__file__).resolve().parent.parent
    skill_src = repo_root / "skill" / SKILL_NAME

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = home / ".atma-ziya" / "backups" / stamp
    results: dict[str, object] = {"installed_skills": [], "configured_mcps": []}

    servers = dict(REMOTE_MCPS)
    if pip_mcps:
        venv_root = home / ".gemini" / "config" / "mcp_venvs"
        for name, spec in PYTHON_MCPS.items():
            cfg = _install_pip_mcp(venv_root, name, spec)
            if cfg:
                servers[name] = cfg

    if antigravity:
        agy_skill = home / ".gemini" / "config" / "skills" / SKILL_NAME
        agy_skill.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(skill_src, agy_skill, dirs_exist_ok=True)
        results["installed_skills"].append(str(agy_skill))

        mcp_cfg = home / ".gemini" / "config" / "mcp_config.json"
        mcp_cfg.parent.mkdir(parents=True, exist_ok=True)
        _backup(mcp_cfg, backup_dir, home)
        data = {"mcpServers": {}}
        if mcp_cfg.is_file():
            try:
                data = json.loads(mcp_cfg.read_text(encoding="utf-8-sig"))
            except ValueError:
                data = {"mcpServers": {}}
        target = data.setdefault("mcpServers", {})
        for k, v in servers.items():
            target.setdefault(k, v)
        mcp_cfg.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        results["antigravity_mcp"] = str(mcp_cfg)

    if claude:
        cla_skill = home / ".claude" / "skills" / SKILL_NAME
        cla_skill.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(skill_src, cla_skill, dirs_exist_ok=True)
        results["installed_skills"].append(str(cla_skill))

        cla_mcp = home / ".claude" / "atma_ziya_mcp_sablon.json"
        cla_mcp.parent.mkdir(parents=True, exist_ok=True)
        claude_servers = {
            k: ({"type": "http", "url": v["serverUrl"]} if "serverUrl" in v else v)
            for k, v in servers.items()
        }
        cla_mcp.write_text(
            json.dumps({"mcpServers": claude_servers}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        results["claude_mcp_template"] = str(cla_mcp)

    results["configured_mcps"] = sorted(servers.keys())
    return results


def uninstall_kit(
    antigravity: bool = True,
    claude: bool = True,
    home_override: Optional[Path] = None,
) -> dict[str, bool]:
    """Remove installed skill copies cleanly without deleting user's other MCPs."""
    home = _home(home_override)
    removed = {"antigravity_skill": False, "claude_skill": False}
    if antigravity:
        p = home / ".gemini" / "config" / "skills" / SKILL_NAME
        if p.exists():
            shutil.rmtree(p)
            removed["antigravity_skill"] = True
    if claude:
        p = home / ".claude" / "skills" / SKILL_NAME
        if p.exists():
            shutil.rmtree(p)
            removed["claude_skill"] = True
    return removed


def status_kit(home_override: Optional[Path] = None) -> dict[str, object]:
    home = _home(home_override)
    return {
        "antigravity_skill": (home / ".gemini" / "config" / "skills" / SKILL_NAME / "SKILL.md").is_file(),
        "claude_skill": (home / ".claude" / "skills" / SKILL_NAME / "SKILL.md").is_file(),
        "claude_mcp_template": (home / ".claude" / "atma_ziya_mcp_sablon.json").is_file(),
    }
