"""Offline APA/Harvard citation cross-checker, fake-DOI/future-year detector, and AI-slop auditor.

Zero external dependencies (Python 3.9+ stdlib only). Works identically on Windows, macOS, Linux.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime

_TR_FOLD = str.maketrans("çğıöşüâîû", "cgiosuaiu")

# Common non-author words that may appear right before "(2024)" in Turkish/English prose
_NARRATIVE_STOPWORDS = frozenset({
    "tablo", "sekil", "grafik", "bolum", "madde", "kanun", "karar", "rapor", "yil", "yili",
    "ocak", "subat", "mart", "nisan", "mayis", "haziran", "temmuz", "agustos", "eylul",
    "ekim", "kasim", "aralik", "turkiye", "ankara", "istanbul", "izmir", "avrupa", "dunya",
    "table", "figure", "fig", "section", "chapter", "report", "act", "law", "year",
    "january", "february", "march", "april", "may", "june", "july", "august",
    "september", "october", "november", "december", "version", "surum", "verisi", "verileri",
    "sonuc", "bulgu", "ornek", "calisma", "arastirma", "tez", "makale", "yontem", "kaynak",
})


def fold_tr(s: str) -> str:
    """Locale-safe Turkish ASCII folding (handles dotted/dotless I/İ correctly)."""
    return s.replace("I", "ı").replace("İ", "i").lower().translate(_TR_FOLD)


# Parenthetical APA/Harvard citations:
# (Yilmaz, 2024), (Kaya & Demir, 2023), (Ozturk vd., 2022), (Smith et al., 2025; Kaya, 2021)
_PAREN_BLOCK_RE = re.compile(r"\(([^()\n]{4,180})\)")
_SINGLE_CITE_RE = re.compile(
    r"([A-ZÇĞİÖŞÜ][A-Za-zÇĞİÖŞÜçğıöşü'-]{1,35})"
    r"(?:\s+(?:ve|&|and)\s+[A-ZÇĞİÖŞÜ][A-Za-zÇĞİÖŞÜçğıöşü'-]{1,35}|\s+(?:vd\.|et\s+al\.))?"
    r"\s*,\s*((?:19|20)\d{2}[a-z]?)"
)

# Narrative APA/Harvard citations:
# Yilmaz (2024), Kaya ve Demir (2023), Ozturk vd. (2022), Smith et al. (2025)
_NARRATIVE_CITE_RE = re.compile(
    r"(?<![A-Za-zÇĞİÖŞÜçğıöşü0-9(])"
    r"([A-ZÇĞİÖŞÜ][a-zçğıöşü'-]{1,35})"
    r"(?:\s+(?:ve|&|and)\s+[A-ZÇĞİÖŞÜ][a-zçğıöşü'-]{1,35}|\s+(?:vd\.|et\s+al\.))?"
    r"\s*\(((?:19|20)\d{2}[a-z]?)\)"
)

# Reference section heading & entries
_REF_HEADING_RE = re.compile(
    r"^(?:#{1,4}\s*)?(?:kaynakça|kaynakca|references|bibliography)\s*:?\s*$",
    re.IGNORECASE,
)
_REF_SURNAME_RE = re.compile(
    r"^(?:[-*•]\s*|\d+[.)]\s*)?([A-ZÇĞİÖŞÜ][A-Za-zÇĞİÖŞÜçğıöşü'-]{1,35})\s*,"
)
_REF_YEAR_RE = re.compile(r"\(((?:19|20)\d{2}[a-z]?)\)|\b((?:19|20)\d{2}[a-z]?)\b")

_DOI_RE = re.compile(r"\b10\.\d{4,9}/[^\s,;)\]>\"']+")
_SUSPICIOUS_DOI_RE = re.compile(
    r"\b(?:10\.(?:xxxx|0000|1234|9999)/[^\s,;)\]>\"']*|"
    r"doi\.org/(?:example|placeholder|xxxx|10\.0000)[^\s,;)\]>\"']*|"
    r"arxiv\.org/abs/0000\.00000)",
    re.IGNORECASE,
)
_PLACEHOLDER_RE = re.compile(
    r"(\[(?:kaynak|atif|atıf|citation|doi|ref|veri\s+eksik|todo|eklenecek|\?)[^\]]*\])",
    re.IGNORECASE,
)

# Patterns matched against Turkish-folded ASCII lowercase text so both UTF-8 and ASCII drafts match
_AI_CLICHES_FOLDED = [
    ("TR-AI-1", re.compile(r"gunumuz(?:un)?\s+hizla\s+(?:degisen|gelisen)"), "AI giris klisesi ('gunumuzun hizla degisen...')"),
    ("TR-AI-2", re.compile(r"sonuc\s+olarak\s*,?\s*bu\s+calisma\s+(?:onemli|degerli)\s+katkilar"), "AI bos sonuc klisesi"),
    ("TR-AI-3", re.compile(r"sadece\s+[^.,;]{3,45}\s+degil\s*,?\s*ayni\s+zamanda"), "Asiri kullanilan 'sadece X degil, ayni zamanda Y' AI kalibi"),
    ("TR-AI-4", re.compile(r"bu\s+baglamda\s+degerlendirildiginde"), "Tekrarlayan dolgu baglac ('bu baglamda degerlendirildiginde')"),
    ("TR-AI-5", re.compile(r"hayati\s+(?:bir\s+)?onem\s+tasimaktadir"), "Abartili AI kalibi ('hayati onem tasimaktadir')"),
    ("TR-AI-6", re.compile(r"kritik\s+bir\s+rol\s+oynamaktadir"), "Kliselesmis AI ceviri kalibi ('kritik bir rol oynamaktadir')"),
    ("EN-AI-1", re.compile(r"\bin\s+today'?s\s+(?:rapidly\s+)?(?:evolving|changing)\s+world\b"), "English AI opening cliche"),
    ("EN-AI-2", re.compile(r"\bdelve\s+into\b|\btapestry\s+of\b|\bunderscores\s+the\s+importance\b|\bin\s+the\s+realm\s+of\b"), "High-signal English LLM vocabulary tell"),
]


@dataclass
class AuditReport:
    in_text_keys: list[str] = field(default_factory=list)
    reference_keys: list[str] = field(default_factory=list)
    missing_in_references: list[str] = field(default_factory=list)
    uncited_in_text: list[str] = field(default_factory=list)
    future_year_citations: list[str] = field(default_factory=list)
    valid_dois: list[str] = field(default_factory=list)
    suspicious_dois: list[str] = field(default_factory=list)
    placeholders: list[tuple[int, str]] = field(default_factory=list)
    ai_cliches: list[tuple[int, str, str]] = field(default_factory=list)
    has_reference_section: bool = False

    @property
    def citation_issue_count(self) -> int:
        return (
            len(self.missing_in_references)
            + len(self.uncited_in_text)
            + len(self.future_year_citations)
            + len(self.suspicious_dois)
            + len(self.placeholders)
        )

    @property
    def issue_count(self) -> int:
        return self.citation_issue_count + len(self.ai_cliches)

    @property
    def verdict(self) -> str:
        return "TEMIZ" if self.issue_count == 0 else "ATMA ZIYAAA!"


def split_body_and_references(text: str) -> tuple[str, str, bool]:
    """Split a markdown/plain-text thesis into (body, references_block, found_heading)."""
    lines = text.splitlines()
    for idx, line in enumerate(lines):
        if _REF_HEADING_RE.match(line.strip()):
            return "\n".join(lines[:idx]), "\n".join(lines[idx + 1 :]), True
    return text, "", False


def extract_in_text_citations(body: str) -> dict[str, str]:
    """Return mapping of normalized 'surname:year' -> display 'Surname, Year'."""
    found: dict[str, str] = {}
    for block in _PAREN_BLOCK_RE.finditer(body):
        inner = block.group(1)
        for m in _SINGLE_CITE_RE.finditer(inner):
            surname, year = m.group(1), m.group(2)
            key = f"{fold_tr(surname)}:{year}"
            found.setdefault(key, f"{surname}, {year}")

    for m in _NARRATIVE_CITE_RE.finditer(body):
        surname, year = m.group(1), m.group(2)
        if fold_tr(surname) in _NARRATIVE_STOPWORDS:
            continue
        key = f"{fold_tr(surname)}:{year}"
        found.setdefault(key, f"{surname}, {year}")

    return found


def extract_references(ref_block: str) -> dict[str, str]:
    """Parse reference entries from Kaynakca/References block -> normalized 'surname:year'."""
    found: dict[str, str] = {}
    for raw in ref_block.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        ms = _REF_SURNAME_RE.match(line)
        if not ms:
            continue
        surname = ms.group(1)
        my = _REF_YEAR_RE.search(line[ms.end() :])
        if not my:
            continue
        year = my.group(1) or my.group(2)
        key = f"{fold_tr(surname)}:{year}"
        found.setdefault(key, f"{surname}, {year}")
    return found


def audit_document(text: str, max_valid_year: int | None = None) -> AuditReport:
    """Run full offline citation, DOI, future-year, placeholder, and AI-slop audit."""
    if max_valid_year is None:
        max_valid_year = datetime.now().year + 1

    body, ref_block, has_refs = split_body_and_references(text)
    in_text = extract_in_text_citations(body)
    refs = extract_references(ref_block) if has_refs else {}

    missing_refs = sorted(v for k, v in in_text.items() if has_refs and k not in refs)
    uncited = sorted(v for k, v in refs.items() if k not in in_text)

    future_years: list[str] = []
    for k, disp in {**in_text, **refs}.items():
        yr_str = k.split(":", 1)[1][:4]
        if yr_str.isdigit() and int(yr_str) > max_valid_year:
            future_years.append(disp)

    valid_dois: list[str] = []
    suspicious_dois: list[str] = []
    for m in _DOI_RE.finditer(text):
        doi = m.group(0).rstrip(".,;)")
        if _SUSPICIOUS_DOI_RE.search(doi):
            suspicious_dois.append(doi)
        else:
            valid_dois.append(doi)
    for m in _SUSPICIOUS_DOI_RE.finditer(text):
        tok = m.group(0).rstrip(".,;)")
        if tok not in suspicious_dois:
            suspicious_dois.append(tok)

    placeholders: list[tuple[int, str]] = []
    cliches: list[tuple[int, str, str]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for pm in _PLACEHOLDER_RE.finditer(line):
            placeholders.append((lineno, pm.group(1)))
        folded_line = fold_tr(line)
        for code, pat, desc in _AI_CLICHES_FOLDED:
            if pat.search(folded_line):
                cliches.append((lineno, code, desc))

    return AuditReport(
        in_text_keys=sorted(in_text.values()),
        reference_keys=sorted(refs.values()),
        missing_in_references=missing_refs,
        uncited_in_text=uncited,
        future_year_citations=sorted(set(future_years)),
        valid_dois=sorted(set(valid_dois)),
        suspicious_dois=sorted(set(suspicious_dois)),
        placeholders=placeholders,
        ai_cliches=cliches,
        has_reference_section=has_refs,
    )
