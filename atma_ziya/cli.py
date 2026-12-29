"""CLI entrypoint for atma-ziya."""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from . import __version__
from .auditor import AuditReport, audit_document
from .installer import install_kit, status_kit, uninstall_kit

DEMO_SAMPLE = """# Ornek Tez Bolumu

Gunumuzun hizla degisen dunyasinda yapay zeka destekli akademik yazim yayginlasmaktadir.
Yilmaz (2024) ve sonraki calismalar atif dogrulamasinin onemli oldugunu gosterir (Kaya & Demir, 2023; Ziya, 2099).
Bazi calismalarda henuz kaynak tamamlanmamistir [kaynak eklenecek] ve ornek DOI 10.xxxx/fake-doi olarak kalmistir.
Gercek calisma ornegi: https://doi.org/10.1038/s41586-023-06221-2 (Ozturk vd., 2022).
Bu baglamda degerlendirildiginde, sadece hiz degil, ayni zamanda dogruluk kritik bir rol oynamaktadir.

## Kaynakca

Yilmaz, A. (2024). Akademik Yazimda Kaynak Dogrulama. DergiPark, 12(2), 45-60.
Ozturk, B., & Celik, C. (2022). Sistematik Derleme Yontemleri. YOK Tez No: 745120.
Arslan, M. (2021). Metinde Hic Anilmayan Unutulmus Kaynak. Ankara Universitesi Yayinlari.
"""


def _print_report(rep: AuditReport) -> None:
    print(f"Metin ici atif sayisi : {len(rep.in_text_keys)}")
    print(f"Kaynakca kaydi sayisi : {len(rep.reference_keys)} (Kaynakca basligi: {'VAR' if rep.has_reference_section else 'YOK'})")
    print(f"Gecerli DOI sayisi    : {len(rep.valid_dois)}")
    print()

    if rep.missing_in_references:
        print(f"[HATA]  Metinde var, Kaynakca'da YOK ({len(rep.missing_in_references)}):")
        for item in rep.missing_in_references:
            print(f"  - {item}")
    else:
        print("[OK]    Tum metin ici atiflar Kaynakca'da mevcut.")

    if rep.uncited_in_text:
        print(f"[UYARI] Kaynakca'da var, metinde HIC ANILMAMIS ({len(rep.uncited_in_text)}):")
        for item in rep.uncited_in_text:
            print(f"  - {item}")
    elif rep.has_reference_section:
        print("[OK]    Kaynakca'daki tum eserler metinde anilmis.")

    if rep.future_year_citations:
        print(f"[HATA]  Gelecekten uydurma yayin yili ({len(rep.future_year_citations)}):")
        for item in rep.future_year_citations:
            print(f"  - {item}")

    if rep.suspicious_dois:
        print(f"[HATA]  Supheli / sahte bicimli DOI ({len(rep.suspicious_dois)}):")
        for d in rep.suspicious_dois:
            print(f"  - {d}")

    if rep.placeholders:
        print(f"[HATA]  Tamamlanmamis yer tutucu / eksik kaynak ({len(rep.placeholders)}):")
        for ln, tok in rep.placeholders:
            print(f"  - Satir {ln}: {tok}")

    if rep.ai_cliches:
        print(f"[UYARI] AI-slop / akademik klise tespitleri ({len(rep.ai_cliches)}):")
        for ln, code, desc in rep.ai_cliches:
            print(f"  - Satir {ln} [{code}]: {desc}")

    print()
    print(f"KARAR : {rep.verdict} (toplam bulgu: {rep.issue_count} | atif/DOI hatasi: {rep.citation_issue_count})")


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8-sig", errors="replace")

    ap = argparse.ArgumentParser(
        prog="atma-ziya",
        description="Atma Ziyaaa! Offline academic citation, fake-DOI & AI-slop catcher + MCP kit (Antigravity + Claude Code)",
    )
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = ap.add_subparsers(dest="cmd")

    p_in = sub.add_parser("install", help="Install atma-ziya skill and academic MCP configs")
    p_in.add_argument("--antigravity", action="store_true")
    p_in.add_argument("--claude", action="store_true")
    p_in.add_argument("--pip-kur", action="store_true", help="Install yoktez, dergipark, tuik, paper-search MCP venvs via pip")

    p_un = sub.add_parser("uninstall", help="Remove installed skill copies")
    p_un.add_argument("--antigravity", action="store_true")
    p_un.add_argument("--claude", action="store_true")

    sub.add_parser("status", help="Show installation status")
    sub.add_parser("demo", help="Run live offline citation & AI-slop audit demo")

    p_au = sub.add_parser("audit", help="Audit a thesis/paper .md or .txt file (exits 1 if issues found)")
    p_au.add_argument("file", nargs="?", type=Path, help="Path to draft file (omit to read stdin)")
    p_au.add_argument("--json", action="store_true", help="Output structured JSON")
    p_au.add_argument(
        "--fail-on",
        choices=["all", "citations"],
        default="all",
        help="Fail CI on all issues (default) or only citation/DOI/placeholder errors",
    )

    args = ap.parse_args(argv)

    if args.cmd == "install":
        both = not args.antigravity and not args.claude
        res = install_kit(
            antigravity=both or args.antigravity,
            claude=both or args.claude,
            pip_mcps=args.pip_kur,
        )
        print("[OK] atma-ziya kuruldu:")
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "uninstall":
        both = not args.antigravity and not args.claude
        res = uninstall_kit(antigravity=both or args.antigravity, claude=both or args.claude)
        print("[OK] Kaldirma sonucu:", json.dumps(res))
        return 0

    if args.cmd == "status":
        print(json.dumps(status_kit(), ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "demo":
        print(f"atma-ziya v{__version__} — 'Atma Ziyaaa!' Cevrimdisi Atif, DOI & AI-Slop Denetimi\n")
        rep = audit_document(DEMO_SAMPLE)
        _print_report(rep)
        return 0

    if args.cmd == "audit":
        text = args.file.read_text(encoding="utf-8-sig", errors="replace") if args.file else sys.stdin.read()
        rep = audit_document(text)
        if args.json:
            payload = asdict(rep)
            payload["issue_count"] = rep.issue_count
            payload["citation_issue_count"] = rep.citation_issue_count
            payload["verdict"] = rep.verdict
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            _print_report(rep)
        fail_count = rep.citation_issue_count if args.fail_on == "citations" else rep.issue_count
        return 1 if fail_count > 0 else 0

    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
