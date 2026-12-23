# Task: check the English term given for dukkha in a Pali line

Each item is one Pali line (Mahāsaṅgīti) that contains a form of dukkha. The English translation does not
render dukkha in this line (the translator left the line empty, merged it into a neighbouring line, or has no
translation), so the dataset gives only the English **term**: the form the word must take here.

## Rules for the form
The word is always 'pain' or 'discomfort'; only its form varies, as English requires:
- noun: pain, discomfort, pains, pain–discomfort;
- adjective (events, feeling, anything said to be painful, agreeing with a noun: jāti dukkhā, dukkhā vedanā): painful, uncomfortable;
- what endures, such as the organs and the other khandhas (yad aniccaṁ taṁ dukkhaṁ, rūpaṁ dukkhaṁ): liable to pain, what's liable to pain;
- persons (dukkhita, dukkhī, dukkhin-): in pain, uncomfortable, experiencing pain, experiencing discomfort;
- dukkhadhamma: subject to pain; dukkhatā: painfulness;
- adverbs (dukkhaṁ seti, dukkhaṁ viharati): uncomfortably, painfully;
- compounds: the dukkha part in its form (dukkhavipāka 'with a painful result', dukkhakkhaya 'ending of pain',
  dukkhassantakaro may be given just as 'pain'), and sukha beside it as pleasure / pleasant.

## The item FAILS only if
1. the term is not a form of 'pain' or 'discomfort' (e.g. suffering, stress, unpleasant, misery), or is the
   opposite (pleasant, pleasure for dukkha); or
2. the form plainly does not fit the Pali grammar or role: e.g. a noun or an abstract ('painfulness') for a
   person (dukkhita), a person form for a thing, an abstract where the Pali has a plain adjective; or
3. the term is meaningless or not English.

NOT failures: pain vs discomfort; 'painful' vs 'liable to pain' where either can be argued; a loose but sensible
rendering of a compound; giving only the dukkha part of a compound; a term for several dukkha words listed together.
When in doubt, pass. Read prev / next for context.

## Output
Write a JSON list to the output file with ONLY the failed items:
`[{"id": "...", "term": "...", "condition": 1|2|3, "reason": "one short sentence"}]`
Write `[]` if none failed. Read every item; do not sample.
