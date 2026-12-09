# Pass 2: lower the "loudness" of dukkha where the context is mild

Pali dukkha is a quieter word than Russian «боль» or English "pain". The meaning stays bodily pain (MN 141:16, the definition): lowering the register changes only the loudness of the word, never adds a "non-bodily" meaning. There is no other equivalent, and «страдание»/"suffering" is never acceptable. So we choose the register from the context:

## Matrix (pick the quietest form that is still true to context)
| | strong / bodily | general / mild / mental |
|---|---|---|
| noun | «боль» / pain | «боль-дискомфорт» or «дискомфорт» / discomfort |
| adjective | «болезненный» / painful | «дискомфортный» / uncomfortable (or «болезненный-дискомфортный» if needed) |
| abstract | «болезненность» | «дискомфортность» |
| liable | «подверженный боли» | «подверженный дискомфорту» |
| adverb | «болезненно» (only where idiomatic: «сердце болезненно сжалось») | «дискомфортно» / uncomfortably |
| dukkhita / dukkhī (not illness) | — | «испытывающий боль-дискомфорт» / in pain, in discomfort |
| dukkhita in illness formula | «болеющий» / ill | |

## Keep «боль» / pain when
- the body is involved: wounds, illness, sores, blows, killing, hunger, cold, body parts, physical feeling (dukkhā vedanā = «болезненное чувство», painful feeling);
- the sutta definition sense in lists: soka-parideva-dukkha-domanassa-upāyāsā («печаль, стенание, боль, грусть, отчаяние»); jāti/jarā/maraṇa lists;
- fixed technical formulas keep the established terms: dukkha ariyasacca «боль», dukkhasamudaya «возникновение боли», dukkhanirodha «устранение боли», dukkhakkhandha «груда боли», dukkhassa anta / antakiriyā «предел боли», sabbadukkha «вся боль», sukha-dukkha pair «приятное и боль» (pleasant and pain).

## Lower to «боль-дискомфорт» / «дискомфорт» / «дискомфортный» when
- desire, longing, separation, worry, social life, fear, grief-like emotional states, consequences of deeds described in general terms, life in saṁsāra in general, kāmā bahudukkhā (owner, SN 4.21: «много-болезненно-дискомфортные» / full of pain and discomfort), kāmā dukkhatarā etc.
- If unsure between strong and mild, choose «боль-дискомфорт» (it covers both).

## ahitāya dukkhāya (115 segments in the canon): no fixed formula (owner)
Decide each place by context: who does what and what it leads to. It may be «к боли», «к дискомфорту» or «к боли-дискомфорту» (both). Owner's choices so far: SN 22.85:21.6, SN 19.1:4.6, SN 19.21:2.7 (dīgharattaṃ, serious) → «к не-благу, к боли-дискомфорту» / «неблагополучия и боли-дискомфорта». dukkhāya there is the neuter noun (dative), the pair of hitāya sukhāya «к благу, к приятному»: «приятное» only because Russian has no noun for sukha.

## What to do
Input is a JSON list (already-processed dataset rows). For each row decide the register and, if the current `ru_from_pali` / `en_swap` / `en_from_pali` is too loud, rewrite ONLY the dukkha word(s) per the matrix (minimal grammatical adjustment, the rest of the sentence unchanged). Do not touch rows where the current choice is right. Never introduce «страдание», "suffering", "stress". No «—» long dash.
Add a field `register`: "боль" | "боль-дискомфорт" | "дискомфорт" (the form used), and a field `changed`: true/false.
Write the full list (same order, same fields plus the two new ones) to the output path in your prompt, validate JSON and count, and reply with: number changed, and 10 example changes (id: old → new).
