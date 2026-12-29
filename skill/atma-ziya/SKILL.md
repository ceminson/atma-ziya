---
name: atma-ziya
description: "Yuksek lisans/doktora tezi, bilimsel makale ve literatur taramasi icin sifir-halusinasyon akademik yazim ve denetim cekirdegi. Tez, makale, YOKTez, DergiPark, TUIK, PubMed/OpenAlex taramasi veya atif/DOI denetimi istendiginde kullanilir."
user-invocable: true
---

# atma-ziya — Sifir Halusinasyon Akademik Yazim ve Denetim Cekirdegi

Bu beceri; tez, sistematik derleme ve bilimsel makale yaziminda **coklu hakemli kaynak taramasi, sifir uydurma atif/DOI ve teslim oncesi otomatik cevrimdisi denetim** uygular.

## 1. Coklu Veri Kaynagi Sirasi
1. **Turkce Akademik & Resmi Veri (MCP):**
   - `yoktez-mcp`: YOK Ulusal Tez Merkezi taramasi (konu, anabilim dali, yil).
   - `dergipark-mcp`: Hakemli Turkce makaleler, tam metin ve kaynakca cekimi.
   - `tuik-mcp`: Resmi TUIK istatistik serileri.
2. **Uluslararasi Hakemli Literatur (MCP):**
   - `paper-search-mcp`: PubMed, OpenAlex, Crossref, Semantic Scholar, arXiv, bioRxiv, DOAJ, CORE.
   - `consensus` & `exa`: Hakemli bulgu sentezi ve guncel literatur kesfi.

## 2. Sifir Halusinasyon ve Kanit Etiketleri
- Dogrulanmayan hicbir DOI, PMID, YOK Tez No, p-degeri veya orneklem sayisi yazilmaz; eksik alan `[VERI EKSIK]` birakilir.
- Notlarda kanit derecesi acikca ayrilir: `[BELGELI]` (birincil calisma), `[OLASI]` (ikincil sentez), `[ACIK KOPRU]` (literatur boslugu), `[CURUTULDU]`.
- Uzun PDF okurken once ilgili cumleler sayfa numarasiyla birebir cikarilir, yorum sonra yazilir.

## 3. Teslim Oncesi Zorunlu Otomatik Denetim
Taslagi teslim etmeden once yerel `atma-ziya` denetcisinden gecir:
```bash
python3 install.py audit tez_taslagi.md
```
- **Metinde var, Kaynakca'da YOK** atiflar = `0`
- **Kaynakca'da var, metinde HIC ANILMAMIS** eserler = `0`
- **Gelecekten uydurma yil, sahte DOI ve yer tutucu** = `0`
- **AI-slop / dolgu kliseler** temizlenir; alintilara, istatistiklere ve kesinlik ifadelerine dokunulmaz.
