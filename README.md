---
license: cc-by-4.0
language:
  - pi
  - ru
  - en
pretty_name: "Dhamma.Gift: the Suttas read by the Suttas' own definitions"
tags:
  - pali
  - pali-canon
  - sutta
  - vinaya
  - buddhism
  - theravada
  - parallel-corpus
  - glossary
task_categories:
  - translation
size_categories:
  - 10K<n<100K
configs:
  - config_name: parallel_pli_ru
    data_files: data/parallel_pli_ru.jsonl
  - config_name: glossary
    data_files: data/glossary.jsonl
---

# Dhamma.Gift: the Suttas read by the Suttas' own definitions

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23491473.svg)](https://doi.org/10.5281/zenodo.23491473)

The Suttas define their own key terms. The question *"Katamañca, bhikkhave, X?"* ("And what, monks, is X?") is answered, and the answer closes with *"idaṁ vuccati X"* ("this is called X"). The texts can also be checked against one another. The Buddha's criterion for any teaching is to check it against the Suttas and the Vinaya, not the authority of whoever reports it ([AN 4.180](https://dhamma.gift/an4.180:2.6?lang=en)).

This dataset is the [Dhamma.Gift](https://dhamma.gift) project's reading of the Pali Canon (Sutta and Vinaya) on that basis. It holds three things, and every record links to the Pali segment it rests on:

| File | What it is |
|---|---|
| `data/parallel_pli_ru.jsonl` | The project's own Russian translation ("o"), segment by segment with the Pali root text (Mahāsaṅgīti edition, SuttaCentral Bilara). |
| `data/glossary.jsonl` | Pali terms with the project's Russian rendering, and the places where the Suttas define each term. |
| `texts/{en,ru}/` | *Principles by Suttas*: the criteria the Suttas give for checking a teaching. *Rationale*: where common renderings of terms such as *dukkha*, *sukha*, *taṇhā*, *upādāna*, *anta*, *kāma* and *kamma* do not fit the Suttas' own definitions, passage by passage. |

## Examples

What the text says, with its place:

- *dukkha* is defined as bodily pain, and mental pain is a separate term, *domanassa*: *"Yaṁ kho, bhikkhave, kāyikaṁ dukkhaṁ kāyikaṁ asātaṁ … idaṁ vuccati, bhikkhave, dukkhaṁ"* ([DN 22](https://dhamma.gift/dn22:18.18?lang=en), [MN 141](https://dhamma.gift/mn141:16.1?lang=en)).
- *sukha*, as a faculty, is bodily pleasant feeling, and the mental one is *somanassa* ([SN 48.36](https://dhamma.gift/sn48.36?lang=en)).
- Where real thirst is described (heat, desert, exhaustion), the texts use *tasinā* / *tasita*, not *taṇhā* ([SN 12.68](https://dhamma.gift/sn12.68?lang=en)). *Taṇhā* goes together with delight and passion and "delights here and there" (*nandīrāgasahagatā tatratatrābhinandinī*, [SN 56.11](https://dhamma.gift/sn56.11?lang=en)).

## Records

`parallel_pli_ru.jsonl`, one line per segment:

```json
{"id": "an10.113:1.3", "text": "an10.113", "pli": "Adhammañca viditvā anatthañca, …", "ru": "Не-дхамму узнав и бесцельное, …", "url": "https://dhamma.gift/an10.113:1.3?lang=ru"}
```

`glossary.jsonl`, one line per term:

| Field | Meaning |
|---|---|
| `pali`, `ru` | The term and the project's Russian rendering |
| `defined_in` | Texts where the term is defined by the formula *"Katamā…? … idaṁ vuccati …"* |
| `definition_url`, `definition_pli` | The first such definition, its link and its Pali |
| `compounds_defined` | Compounds of the term that have a definition of their own |
| `pattern_hits` | Texts matched by the definition patterns *Katam…? / … vuccati* (candidates, reviewed over time) |
| `pattern_hits_broad`, `vinaya_hits` | Wider patterns (*Ko…*, *ayaṁ…*, *Kiñ…*, *ariyassa vinaye*), and the Vinaya's Vibhaṅgas |
| `definition_type` | Only for the canon's special definitions: `ariyassa vinaye` (the word as the noble one's training uses it) or `assutavā puthujjano bhāsati` (the canon's sense against the worldling's) |
| `forms` | The term's inflected forms whose DPD headwords include it (`samudda`: `samuddo`, `samuddassa`…); absent when DPD has none |

The glossary is filled in gradually. Terms without a definition yet have empty lists.

## Scope

- **Covered:** the four Nikāyas, the Udāna, Itivuttaka and Sutta Nipāta, and the Vinaya's Vibhaṅgas.
- **Translation:** the Russian translation covers a part of the canon, 844 texts so far, and grows.
- **Not included:** the Abhidhamma, and translations by other authors.

## Cite

Dhamma.Gift. *Dhamma.Gift: the Suttas read by the Suttas' own definitions* (dataset). Zenodo. https://doi.org/10.5281/zenodo.23491473 (all versions).

All the materials here (translations, glossary, texts) are a work in progress ([Principles of Translation, 1](https://dhamma.gift/docs/principles/)). When something is finalized, it will be marked as finalized. Mistakes are corrected as they are found: the data is rebuilt every week, and every quarter a release gets its own DOI. To cite the exact text you used, give that release's DOI; for the current text, the DOI above (all versions). A mistake found in an older release may already be corrected in the current one.

## Sources and license

- **The project's own content** is licensed CC BY 4.0: commercial use is allowed, with attribution to Dhamma.Gift and a link to https://dhamma.gift. This covers the Russian translation, the glossary renderings and the texts.
- **The Pali root text** is from [SuttaCentral](https://suttacentral.net) (CC0).

Built by `build.py` from public sources:
- [dhammagift/offline-data](https://github.com/dhammagift/offline-data): the translations;
- [suttacentral/sc-data](https://github.com/suttacentral/sc-data): the Pali;
- [dhammagift/dg-docs](https://github.com/dhammagift/dg-docs): the texts;
- the project's glossary sheet.

The same material is readable on the site: [Principles by Suttas](https://dhamma.gift/docs/sutta/), [Rationale](https://dhamma.gift/docs/rationale/), [Hatthipada](https://dhamma.gift/hatthipada/?lang=en) (the four noble truths, every word opened by the Suttas' definitions), [llms-full.txt](https://dhamma.gift/llms-full.txt).

## Pali manuscripts online

Where the Pali canon can be seen in manuscripts, tradition by tradition. Our edition: the printed edition of that tradition we compare line by line on [dhamma.gift](https://dhamma.gift/docs/user/compare) (SR: Siam Rath, BJT: Buddha Jayanti, VRI: Chaṭṭha Saṅgāyana). The list is open; corrections and additions are welcome via issues.

| Tradition (script) | Our edition of it | Collection | Where the scans are | What it holds |
|---|---|---|---|---|
| Central Thailand (Khom) | SR | Thai, Lao and Cambodian manuscripts, British Library | [British Library, Asian and African studies blog](https://britishlibrary.typepad.co.uk/asian-and-african/thai.html) | the list of what is digitised |
| Central Thailand and Mon (Khom, Mon, Thai) | SR | EAP1123: Thai and Mon manuscripts | [British Library, EAP1123](https://eap.bl.uk/collection/EAP1123-6) | Mon, Khom and Thai scripts |
| Central Thailand (Khom) | SR | Thai manuscripts, Penn Libraries | [OPenn](https://openn.library.upenn.edu/Data/0002/html/mscoll390_item2981.html) | Khom-script manuscripts (an example item) |
| Sri Lanka (Sinhala) | BJT | Pali Manuscripts, John Rylands Library, University of Manchester | [Manchester Digital Collections](https://www.digitalcollections.manchester.ac.uk/collections/pali) | 21 manuscripts, almost all from Sri Lanka |
| Sri Lanka (Sinhala) | BJT | Paramaththa | [AISLS: Paramaththa](https://www.aisls.org/paramaththa/) | hundreds of manuscripts from Sri Lankan vihāras, Pali and Sinhala sections |
| Sri Lanka (Sinhala) | BJT | British Library Sinhalese Manuscripts Pilot Digitisation Project | [AISLS: the project](https://aisls.org/british-library-sinhalese-manuscripts-pilot-digitisation-project/index.html) | among them the Dīgha and Majjhima Nikāya |
| Myanmar (Burmese) | VRI | U Pho Thi Library, Thaton | [Myanmar Manuscript Digital Library](https://mmdl.utoronto.ca) | a monastic library of Lower Myanmar |
| Myanmar (Burmese) | VRI | Bagaya Monastery collection (National Library of Myanmar) | [Myanmar Manuscript Digital Library](https://mmdl.utoronto.ca) | a monastery of Upper Myanmar |
| Myanmar (Burmese) | VRI | Fragile Palm Leaves collection | [British Library, EAP1150](https://eap.bl.uk/project/EAP1150) · [BDRC](https://www.bdrc.io) (the full collection, being digitised) | 300 Pali and Burmese manuscripts in Burmese script (EAP); the same collection on BDRC |
| Lanna, Northern Thailand (Tham Lanna) | not yet | Digital Library of Northern Thai Manuscripts | [CrossAsia](https://iiif.crossasia.org/s/lanna) (e.g. [a collection with the Dhammacakkappavattana, Wat Phra That Chang Kham, Nan](https://iiif.crossasia.org/s/lanna/manifests/555054)) | over 5,800 manuscripts from Northern Thai monasteries; the portal joins several collections (Preservation of Northern Thai Manuscripts Project, Harald Hundius collection and others), each manuscript with its monastery |
| Laos (Tham Lao) | not yet | Digital Library of Lao Manuscripts | [CrossAsia](https://iiif.crossasia.org/s/dllm) | manuscripts from monasteries across Laos |
| Laos (Tham Lao) | not yet | EAP1398: Lao manuscripts, British Library | [British Library, EAP1398](https://eap.bl.uk/archive-file/EAP1398-2-868) | among them commentaries on the Dhammacakka |
| Laos, Luang Prabang (Tham Lao, Tham Lue) | not yet | DREAMSEA: Luang Prabang monasteries | [DREAMSEA](https://dreamsea.co) · [vHMML Reading Room](https://www.vhmml.org/readingRoom/) | Pali, Lao and Lue |
| Cambodia (Khmer) | not yet | Khmer Manuscript Heritage Project (FEMC) | [BDRC](https://khmer-manuscripts.bdrc.io) | manuscripts from Cambodian monasteries |
| Cambodia (Khmer) | not yet | Buddhist Institute Tipiṭaka, Phnom Penh 1929-1969 (a printed edition, not manuscripts) | [5000-years.org](https://5000-years.org/kh/albums/1387) (scans) · [siliconwat/khmer-tipitaka-transcription](https://huggingface.co/datasets/siliconwat/khmer-tipitaka-transcription) (typed text, CC0) | the 110 printed volumes, Pali with Khmer translation |
| Shan (Shan, Tai Lue, Tai Khün) | not yet | SEnMai: Shan manuscripts | [Bodleian Libraries](https://senmai.bodleian.ox.ac.uk) | Shan manuscripts in UK and Southeast Asian collections |

**Catalogues across collections**

| Catalogue | Link | What it covers |
|---|---|---|
| Buddhist Digital Resource Center (BDRC) | [library.bdrc.io](https://library.bdrc.io) | hosts several of the collections above (Fragile Palm Leaves, the Khmer FEMC collection) and many more Buddhist manuscripts |
| CrossAsia, Berlin State Library | [iiif.crossasia.org](https://iiif.crossasia.org) | the Lanna and Lao manuscript libraries, with search by title |
| Endangered Archives Programme, British Library | [eap.bl.uk](https://eap.bl.uk) | projects across Southeast Asia (EAP1123, EAP1150, EAP1398 and others) |
| vHMML Reading Room, Hill Museum & Manuscript Library | [vhmml.org](https://www.vhmml.org/readingRoom/) | DREAMSEA and other collections |
| ECHO, Max Planck Institute for the History of Science (archived) | [Fragile Palm Leaves](https://echo.mpiwg-berlin.mpg.de/content/buddhism/fplf) | an experimental, incomplete catalogue of the Burmese Fragile Palm Leaves manuscripts; no longer updated. In print: Peter Nyunt, *A Descriptive Catalogue of Burmese Manuscripts in the Fragile Palm Leaves Collection*, ed. Claudio Cicuzza (2014-2015) |

---

**По-русски.** Собственный русский перевод проекта Dhamma.Gift («o»), сегмент к сегменту с пали. Глоссарий терминов с местами, где сутты сами их определяют. «Принципы по суттам» и «Обоснование». Каждая запись ссылается на сегмент на dhamma.gift. Лицензия CC BY 4.0: можно использовать, в том числе коммерчески, со ссылкой на Dhamma.Gift.

В разделе «Pali manuscripts online» собраны рукописи палийского канона онлайн по традициям (Таиланд, Шри-Ланка, Мьянма, Ланна, Лаос, Камбоджа, шаны) и сводные каталоги.
