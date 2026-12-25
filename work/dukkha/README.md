# Dukkha substitution dataset (English), draft 2026-12-22

One row per Pali line that contains dukkha / dukha (any form), in DN, MN, SN, AN, KN books and the Vinaya, with the Sujato (suttas) or Brahmali (Vinaya) translation of that line. Only the word(s) for dukkha were changed (and sukha in the same line); everything else is the translator's own text, except the lines marked recast.

Files: `dataset_lines.csv` (the reviewer sheet "lines", without the free "check" column; built by `scripts/review_sheet.py`) and `data/dukkha_en.jsonl` at the repository root (the same rows as JSON with Pali neighbours and edition data; built by `scripts/export_jsonl.py`). `scripts/invariants.py` checks that the counts add up. This README mirrors the sheet "README".

## Columns

| column | meaning |
|---|---|
| ref | SuttaCentral segment id (book, sutta, line) |
| link | the line on test.dhamma.gift, substituted translation, in context |
| pali | the Pali line (Mahāsaṅgīti) |
| dukkha words | the dukkha forms in this Pali line |
| translator | sujato / brahmali |
| translation (original) | the translator's text of this line, unchanged |
| translation (substituted) | the same text after substitution (bold); in term-only rows every dukkha still gets a rendering: the form alone where the line is empty or untranslated, or the form appended in [ ] where the translator dropped it (the edited translation files are not changed) |
| status | see below |
| form required by the Pali | for term-only rows: the term in the form the Pali requires |
| translator: previous / next line | the translator's text of the neighbouring lines: where a translator merged or abbreviated a passage, the word is often there |
| check | free column for the reviewer (sheet only) |
| change type | for changed lines: noun, adjective:painful, adjective:liable, adjective:subject (dukkhadhamma), dukkhita, adverb, compound, abstract, neutral, register (discomfort), number (pains), sukha, recast |
| result | passed / open / failed. Each line is assessed by itself, against the definition and the other passages of the Suttas and the Vinaya, not against the received rendering. passed: with ‘pain’ the line is true as it stands. open: the line shows a difficulty that the received rendering had concealed: it also names the samudaya, nirodha, khaya or anta of dukkha, and the reading of these other terms is not settled. failed: with ‘pain’ the line becomes meaningless, or contradicts the definition or another passage, and the Suttas and the Vinaya nowhere explain it. Where nothing was tested, result repeats the status: term only (no word for dukkha in the translation to substitute) or not dukkha. In data/dukkha_en.jsonl: term_only, not_dukkha. |

How open is set (`is_open` in `scripts/review_sheet.py`), on the lower-cased pali column of a passed row:

- R1, compound: `dukk?ha(samuday|nirodh|kkhay)|dukkhassant|dukkhanta(ṁ|gu)`
- R2, genitive: `dukkhass|dukkhānaṁ|dukkhakkhandhassa` and, in the same line, `(^|[^a-zāīūṁṃṅñṭḍṇḷ])(samuday|nirodh|khay|antakiriy|antakar|antamakāsi|antagū|(antaṁ|anto|antampi|esevanto)($|[^a-zāīūṁṃṅñṭḍṇḷ]))`

## Status

| status | meaning | rows |
|---|---|---|
| substituted | the word for dukkha in this line was replaced | 3076 |
| substituted: dukkha is in the neighbouring Pali line | verse order: the translator moved the word into this English line; replaced where it stands | 61 |
| substituted: dukkha is in the abbreviated Pali formula (…pe…) | the Pali line abbreviates a formula with …pe…; the translator spelled it out with the word for dukkha; replaced where it stands | 27 |
| unchanged: the translation already fits | the translator's wording already renders dukkha as required (pain, painful …) | 1102 |
| unchanged: dukkha is rendered in a neighbouring English line | verse order: the word for this line's dukkha stands in the English line next to it (already as required) | 35 |
| term only: no word for dukkha in this line of the translation | the translator left dukkha out of this line (abbreviated or rephrased); the form required by the Pali is appended in [ ] to the translator's line | 347 |
| term only: translator left this line empty (see neighbouring lines) | the translation of this Pali line is merged into a neighbouring line or abbreviated; the line shows the form required by the Pali alone | 624 |
| term only: no English translation of this text | no Sujato / Brahmali translation exists (e.g. Bv, parts of Ja); the line shows the form required by the Pali alone | 334 |
| term only: dukkha in another edition, not in the SuttaCentral text | dukkha stands in this line in another edition (SR, BJT, VRI, PTS), mostly where it spells out what the SuttaCentral text (which the translations follow) abbreviates with …pe…; the pali column adds that edition's text; the line shows the form required by the Pali. Of 391 candidate lines, 207 are alignment overlaps (the word belongs to a neighbouring line) or misprints (BJT Thag 16.2 'so dukkho' for dakkho 'clever'), listed in checks/other_editions_only.csv | 184 |
| not dukkha (another word) | dukkh- in another word: a name, udukkhala 'mortar, hinge', dukkhama 'hard to endure'; left out | 28 |

Total: 5818 rows.

**recast**: replacing the word alone was not enough, and the surrounding phrase of the original translation was reworded to follow the Pali: the verb or the subject changed, the word order, the neighbouring words (e.g. 'results in suffering' → 'has a painful result'; 'much suffering' → 'liable to much pain'; 'a happy person' → 'someone experiencing pleasure'). Not recast: the regular forms painful, liable to pain, experiencing pain, painfulness, neither painful nor pleasant, 'too' for pi, a changed article or copula.

## Numbers

| | |
|---|---|
| substituted lines (all three 'substituted' statuses) | 3164 |
| of them recast | 179 |
| tested: 3164 substituted + 1137 where the translation already fitted = 4301; of them passed | 3442 |
| open: marked automatically by the Pali line (dukkha in a compound with samudaya, nirodha, khaya or anta, or in the genitive with one of these words), 25 December 2026 | 859 |
| failed | 0 |
| not tested: term only 1489, not dukkha 28 | 1517 |

- How the term-only forms were tested: the 1035 distinct (Pali line, form) pairs behind the 1305 term-only rows, read the same way against the Rules; 21 deliberately broken forms mixed in, all 21 caught; 2 real errors found and fixed (Ja 480:2.1, 2.3 'liable to pain' → 'painful', rebirth and death being events; Bv 2:6.3 fixed the same way).
- Re-check, 24 December 2026: every row not yet checked by Claude in its current form (substituted pairs, term-only and other-edition forms, the 1137 rows already fitting) read again against the Rules; 40 deliberately broken lines mixed in, all 40 caught; 3 other-edition forms corrected, 1 BJT misprint row removed (check_rerun/).
- English grammar of the substitution: all 1823 distinct substituted lines read for errors at the changed words (article, agreement, doubled words); no error found; every plainly ungrammatical planted line caught (check_grammar/).

## Rules

The word is always ‘pain’ or ‘discomfort’; only its form varies, as English requires. For example: pain, discomfort, pain–discomfort (noun); painful, uncomfortable (events, feeling); liable to pain (what endures, such as the organs and the other khandhas); in pain, uncomfortable, experiencing pain, experiencing discomfort (persons); subject to pain (dukkhadhamma); painfulness (dukkhatā); and the corresponding adverbs. The particle pi is kept as ‘too’ (birth too is painful).
