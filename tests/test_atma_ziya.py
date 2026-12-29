"""Unit and isolated E2E tests for atma-ziya."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from atma_ziya.auditor import audit_document, fold_tr
from atma_ziya.installer import install_kit, status_kit, uninstall_kit


class TestAuditor(unittest.TestCase):
    def test_clean_thesis_passes_zero_issues(self):
        doc = """# Giris
Yilmaz (2024) ve diger arastirmacilar bu yontemi dogrulamistir (Ozturk vd., 2022).
Tablo (2024) ve Ocak (2024) ifadeleri yazar atfi sanilmamalidir.
Veri kaynagi: https://doi.org/10.1038/s41586-023-06221-2

## Kaynakca
Yilmaz, A. (2024). Ornek Calisma. DergiPark.
Ozturk, B., & Kaya, C. (2022). Ikinci Calisma. YOK Tez.
"""
        rep = audit_document(doc, max_valid_year=2027)
        self.assertTrue(rep.has_reference_section)
        self.assertEqual(rep.issue_count, 0)
        self.assertEqual(rep.verdict, "TEMIZ")
        self.assertEqual(len(rep.valid_dois), 1)

    def test_catches_parenthetical_and_narrative_orphans_and_uncited(self):
        doc = """# Yontem
Kaya ve Demir (2023) bulgulari ile onceki calismalar (Celik, 2022) ortusmektedir.

## Kaynakca
Arslan, M. (2021). Metinde Hic Gecmeyen Eser.
"""
        rep = audit_document(doc, max_valid_year=2027)
        self.assertIn("Kaya, 2023", rep.missing_in_references)
        self.assertIn("Celik, 2022", rep.missing_in_references)
        self.assertIn("Arslan, 2021", rep.uncited_in_text)
        self.assertEqual(rep.citation_issue_count, 3)
        self.assertEqual(rep.verdict, "ATMA ZIYAAA!")

    def test_catches_future_year_hallucinations(self):
        doc = """# Tartisma
Gelecekten uydurma kaynak (Ziya, 2099).

## Kaynakca
Ziya, A. (2099). Aslan Avi Uzerine.
"""
        rep = audit_document(doc, max_valid_year=2027)
        self.assertIn("Ziya, 2099", rep.future_year_citations)
        self.assertEqual(rep.verdict, "ATMA ZIYAAA!")

    def test_catches_fake_doi_placeholders_and_ascii_or_utf8_cliches(self):
        doc = """# Tartisma
Gunumuzun hizla degisen dunyasinda bu baglamda degerlendirildiginde sonuc kritik bir rol oynamaktadir [kaynak eklenecek].
In today's rapidly evolving world we delve into the tapestry of fake papers.
Sahte DOI: 10.xxxx/placeholder-123 ve https://arxiv.org/abs/0000.00000
"""
        rep = audit_document(doc, max_valid_year=2027)
        self.assertEqual(len(rep.suspicious_dois), 2)
        self.assertEqual(len(rep.placeholders), 1)
        codes = {c for _, c, _ in rep.ai_cliches}
        self.assertIn("TR-AI-1", codes)
        self.assertIn("TR-AI-4", codes)
        self.assertIn("TR-AI-6", codes)
        self.assertIn("EN-AI-1", codes)
        self.assertIn("EN-AI-2", codes)

    def test_turkish_surname_folding(self):
        self.assertEqual(fold_tr("ŞÜKRÜ İNANÇ"), "sukru inanc")
        doc = """# Bulgular
Bulgular dogrulandi (Şahin, 2025).

## Kaynakca
Sahin, D. (2025). Turkce Karakter Testi.
"""
        rep = audit_document(doc, max_valid_year=2027)
        self.assertEqual(rep.missing_in_references, [])
        self.assertEqual(rep.uncited_in_text, [])
        self.assertEqual(rep.issue_count, 0)


class TestInstallerAndCLI(unittest.TestCase):
    def test_install_backs_up_preserves_mcps_and_uninstalls(self):
        with tempfile.TemporaryDirectory() as td:
            fh = Path(td)
            mcp = fh / ".gemini" / "config" / "mcp_config.json"
            mcp.parent.mkdir(parents=True)
            mcp.write_text(
                json.dumps({"mcpServers": {"my-custom-mcp": {"command": "echo"}}}),
                encoding="utf-8",
            )

            res = install_kit(antigravity=True, claude=True, pip_mcps=False, home_override=fh)
            self.assertIn("consensus", res["configured_mcps"])
            st = status_kit(home_override=fh)
            self.assertTrue(st["antigravity_skill"])
            self.assertTrue(st["claude_skill"])
            self.assertTrue(st["claude_mcp_template"])

            # Backup created and existing MCP preserved
            backups = list((fh / ".atma-ziya" / "backups").rglob("mcp_config.json"))
            self.assertEqual(len(backups), 1)
            merged = json.loads(mcp.read_text(encoding="utf-8"))
            self.assertIn("my-custom-mcp", merged["mcpServers"])
            self.assertIn("consensus", merged["mcpServers"])

            rem = uninstall_kit(antigravity=True, claude=True, home_override=fh)
            self.assertTrue(rem["antigravity_skill"])
            self.assertTrue(rem["claude_skill"])

    def test_cli_audit_exit_codes_fail_on_and_bom_stdin(self):
        inst = ROOT / "install.py"
        with tempfile.TemporaryDirectory() as td:
            f_bad = Path(td) / "bad.md"
            f_bad.write_text("Test (Kaya, 2024).\n\n## Kaynakca\n", encoding="utf-8")
            r1 = subprocess.run(
                [sys.executable, str(inst), "audit", str(f_bad), "--json"],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(r1.returncode, 1)
            data = json.loads(r1.stdout)
            self.assertIn("Kaya, 2024", data["missing_in_references"])
            self.assertEqual(data["verdict"], "ATMA ZIYAAA!")

            # Cliché-only draft fails on default (--fail-on all) but passes on --fail-on citations
            f_cliche = Path(td) / "cliche.md"
            f_cliche.write_text(
                "Gunumuzun hizla degisen dunyasinda calisma yapildi (Kaya, 2024).\n\n## Kaynakca\nKaya, A. (2024). Baslik.\n",
                encoding="utf-8",
            )
            r_all = subprocess.run(
                [sys.executable, str(inst), "audit", str(f_cliche)],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(r_all.returncode, 1)
            r_cit = subprocess.run(
                [sys.executable, str(inst), "audit", str(f_cliche), "--fail-on", "citations"],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(r_cit.returncode, 0)

            # UTF-8 BOM over stdin (Windows compatibility)
            bom_input = "\ufeffTemiz metin (Şahin, 2024).\n\n## Kaynakca\nSahin, A. (2024). Baslik.\n"
            r_stdin = subprocess.run(
                [sys.executable, str(inst), "audit"],
                input=bom_input,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(r_stdin.returncode, 0)


if __name__ == "__main__":
    unittest.main()
