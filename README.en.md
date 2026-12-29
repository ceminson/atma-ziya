# atma-ziya

[![CI](https://github.com/ceminson/atma-ziya/actions/workflows/ci.yml/badge.svg)](https://github.com/ceminson/atma-ziya/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-B0180E.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-211B16.svg)](pyproject.toml)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-0%20(stdlib)-54473D.svg)](atma_ziya/auditor.py)

> *Named after Ziya — Turkish cinema's legendary tall-tale teller who swore he hunted lions with a pocketknife. The Turkish equivalent of **"Source: Trust me bro."***

**Zero-dependency offline citation, fake-DOI, future-year & AI-slop auditor + one-command academic MCP kit (YOKTez, DergiPark, TUIK, PubMed, OpenAlex, Crossref, Consensus, Exa) for Google Antigravity and Claude Code.**

[Turkce README](README.md)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/demo-terminal-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/demo-terminal.svg" />
    <img src="assets/demo-terminal.svg" alt="atma-ziya offline citation, fake-DOI and AI-slop audit demo" width="880" />
  </picture>
</p>

## Quick Start
```bash
git clone https://github.com/ceminson/atma-ziya.git
cd atma-ziya
python3 install.py demo
python3 install.py audit my_thesis_draft.md
python3 install.py audit my_thesis_draft.md --fail-on citations --json
python3 install.py install --pip-kur
```

## What It Catches (100% Offline, Pure Python Stdlib)
- **Ghost Citations (Parenthetical & Narrative):** Catches both `(Kaya & Demir, 2023)` and `Yilmaz (2024)` missing from `References` / `Kaynakca`, with locale-safe Turkish Unicode surname folding (`Ş/İ/Ğ/Ü/Ö/Ç`).
- **Uncited Bibliography Entries:** Flags entries sitting in `References` that are never cited in the body.
- **Time-Traveling Years:** Flags impossible future publication years (e.g., `(Ziya, 2099)`).
- **Fake DOIs & Leftover Placeholders:** Catches `10.xxxx/...`, `10.0000/...`, `arxiv.org/abs/0000.00000`, `[citation needed]`, and `[kaynak eklenecek]`.
- **Bilingual AI-Slop Tells:** Flags Turkish & English LLM academic clichés with exact line numbers (handles both UTF-8 and ASCII-folded Turkish).
- **Backup-First Dual-Agent Installer:** Installs the `atma-ziya` skill and academic MCP servers for both Google Antigravity and Claude Code without touching unrelated MCPs.

## License
[MIT](LICENSE)
