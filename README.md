# atma-ziya

[![CI](https://github.com/ceminson/atma-ziya/actions/workflows/ci.yml/badge.svg)](https://github.com/ceminson/atma-ziya/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-B0180E.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-211B16.svg)](pyproject.toml)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-0%20(stdlib)-54473D.svg)](atma_ziya/auditor.py)

> *"Aslan avladim, 2099 Nature makalesi buldum..." — **Atma Ziyaaa!***

**Google Antigravity ve Claude Code icin sifir harici bagimlilikli tez & akademik makale denetcisi: cevrimdisi APA/Harvard atif-kaynakca capraz kontrolu, sahte DOI & gelecekten uydurma yil yakalayici, AI-slop tarayicisi ve tek komutta YOKTez / DergiPark / TUIK / PubMed MCP kurucusu.**

[English README](README.en.md)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/demo-terminal-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/demo-terminal.svg" />
    <img src="assets/demo-terminal.svg" alt="atma-ziya offline citation, fake-DOI and AI-slop audit demo" width="880" />
  </picture>
</p>

## Neyi Yakalar?
Tez, makale veya literatur taramasi yazarken yapay zekanin en sik "attigi" 5 hata:
1. **Hayalet atif:** Metinde `Yilmaz (2024)` veya `(Kaya & Demir, 2023)` gecer ama Kaynakca'da yoktur.
2. **Unutulmus kaynakca satiri:** Kaynakca'da durur ama metinde hic anilmamistir.
3. **Gelecekten uydurma yil:** `(Ziya, 2099)` gibi henuz yayinlanmamis hayali tarihler.
4. **Sahte DOI ve yer tutucular:** `10.xxxx/...`, `10.0000/...`, `arxiv.org/abs/0000.00000` veya taslakta unutulan `[kaynak eklenecek]` notlari.
5. **AI-slop akademik kliseler:** *"Gunumuzun hizla degisen dunyasinda..."*, *"sadece X degil, ayni zamanda Y"*, *"delve into"* gibi kaliplar (hem Turkce UTF-8 hem ASCII yazimda yakalar).

---

## 30 Saniyede Baslangic (macOS, Windows, Linux)

```bash
git clone https://github.com/ceminson/atma-ziya.git
cd atma-ziya

# 1. Canli "Atma Ziyaaa!" denetim demosunu calistir
python3 install.py demo

# 2. Kendi tez veya makale taslagini saniyeler icinde denetle (100% cevrimdisi)
python3 install.py audit tez_taslagi.md

# 3. Yalniz atif/DOI hatalarinda CI kir, AI kliselerini uyari birak
python3 install.py audit tez_taslagi.md --fail-on citations --json

# 4. Antigravity + Claude Code'a atma-ziya becerisini ve akademik MCP'leri kur (yedek alarak)
python3 install.py install --pip-kur
```

*(Windows'ta `python3` yerine `python` yazabilirsiniz. `--pip-kur` olmadan yalniz beceri + `consensus`/`exa` sablonu kurulur; `--pip-kur` ile `yoktez-mcp`, `dergipark-mcp`, `tuik-sdmx-mcp` ve `paper-search-mcp` izole venv olarak kurulur.)*

## Denetim Matrisi (`audit` komutu)

| Kontrol | Ne Yakalar? |
|---|---|
| **Metin -> Kaynakca (Parantez + Anlatim)** | Hem `(Kaya & Demir, 2023)` hem `Yilmaz (2024)` / `Ozturk vd. (2022)` bicimlerini Turkce harf katlamasiyla (`Ş/İ/Ğ/Ü/Ö/Ç`) Kaynakca'da arar |
| **Kaynakca -> Metin** | Kaynakca'da yer alip metinde hic anilmamis eserleri ayirir |
| **Gelecekten Yayin Yili** | Mevcut yil + 1 ustundeki imkansiz atif yillarini yakalar |
| **Sahte DOI & Yer Tutucu** | Gecerli DOI sayisini cikarir; `10.xxxx/...`, `10.0000/...`, `arxiv 0000.00000` ve `[kaynak eklenecek]` / `[?]` izlerini bulur |
| **AI-Slop Tarayicisi** | Turkce (UTF-8 ve ASCII) + Ingilizce yuksek sinyalli LLM dolgu kaliplarini satir numarasiyla raporlar |
| **CI / Otomasyon** | Sorun varsa cikis kodu `1` (`ATMA ZIYAAA!`), temizse `0` (`TEMIZ`) dondurur (`--json` destekli) |

## Baglanan Akademik Kaynaklar (MCP)
- **Turkce Tez, Dergi & Resmi Veri:** `yoktez-mcp` (YOK Ulusal Tez Merkezi), `dergipark-mcp` (DergiPark), `tuik-mcp` (TUIK)
- **Uluslararasi Literatur:** `paper-search-mcp` (PubMed, OpenAlex, Crossref, arXiv, bioRxiv, DOAJ, CORE), `consensus`, `exa`

## Testler
```bash
python3 -m unittest discover -s tests -v
```

## Lisans
[MIT](LICENSE)
