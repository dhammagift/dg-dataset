# Lines with no available translation: check on the Pali (owner 2026-12-09)


## Why pain AND discomfort is not interpretation (owner 2026-12-11; repeat it wherever the register is discussed)
dukkha is defined in the Suttas (MN 141:16, SN 48.36): "kāyikaṁ dukkhaṁ kāyikaṁ asātaṁ … dukkhaṁ asātaṁ vedayitaṁ",
bodily pain, bodily discomfort (asāta = unpleasant, uncomfortable). Discomfort is IN the definition, next to pain. dukkha
is one everyday word for the whole range, even more everyday than our "pain". English has no one such word, so the
range takes two: "pain" / "discomfort". Choosing between them by context is covering the one defined meaning, not
exegesis, not our softening. The exegesis is "suffering": it raises the register and turns an everyday word into a
doctrinal term the definition does not have. Never describe the pain / discomfort choice as "our interpretation".

A compound can mean different things in different suttas: appadukkhavihārī is praise in DN 8 ("living with little
discomfort") but blame in AN 3.100:2.2 (a petty person, opposed to appamāṇavihārī; there "living in pain"). Check the
context before carrying a rule from one place to another.

These lines have no third-party Russian translation and no Sujato / Brahmali English. We do NOT translate them.
For each dukkha word in the line, say which replacement word fits in the Pali sentence and whether the reading holds.

Words, in the part of speech the Pali has (same matrix as RU_SWAP.md and EN_SWAP.md):
- noun: «боль» / «боль-дискомфорт» / «дискомфорт» (pain / discomfort);
- adjective, predicate of a thing: «болезненный» (EN "liable to pain"); attribute: «болезненный» / «дискомфортный»
  (EN "painful" / "uncomfortable");
- bahuvrīhi (bahudukkha): «многоболезненный» (EN "liable to much pain"); tatpuruṣa (dukkhakkhandha): noun;
- adverb: «дискомфортно» (uncomfortably); dukkhī / dukkhita: «испытывающий боль / дискомфорт», «болеющий» / «заболел»
  where someone is really ill (EN "in pain", never "ill");
- not dukkha at all (dukkaṭa, dakkha, dukkara, udukkhala): say so.
Register: «боль» for the body, the definition lists, the truths and fixed formulas; «боль-дискомфорт» for results of
deeds and ahitāya dukkhāya, and when unsure; «дискомфорт» only for the clearly mild.

## Other editions
`variants` gives this line in the other editions where they differ from the main Pali (`pali`, edition `pali_source`),
`dukkha_in` the editions that have dukkha in this line, `dukkha_counts` how many times each has it.
`dukkha_not_in_main` true: the main Pali has no dukkha here, another edition has it. A translator may have followed
another edition: align the translation with the edition it follows and say which in the note (e.g. "per BJT").

## Output
A JSON list, same order, one object per input line:
{"id": ..., "words": "the dukkha word(s) in the line",
 "grammar": "short note in Russian: часть речи, падеж, к чему относится",
 "ru_word": "the fitting Russian word(s) in the needed form, e.g. «болезненна», «боли-дискомфорта»",
 "en_word": "the same in English",
 "fits": true | false, "note": "why it fits or what breaks; '' if obvious"}
No translation of the whole line. No long dash «—».
