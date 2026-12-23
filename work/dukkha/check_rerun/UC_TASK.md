# Task: check lines left UNCHANGED (report only)

Each item: a Pāli line (`pali`) with a form of dukkha (`dukkha_words`) and the received English translation
(`en`, Sujato / Brahmali). We left the English as it is, because the translator already renders dukkha here with a
form of "pain" or "discomfort". `prev` / `next` are the neighbouring lines for context. `n` = how many dataset lines
share this exact pair.

## The item FAILS only if
1. a dukkha word of this Pāli line is rendered in `en` by a word that is not a form of "pain" or "discomfort"
   (e.g. suffering, stress, unsatisfactory, misery, unhappy, unpleasant, hard, ill, neutral for adukkhamasukha),
   or by the opposite (pleasure, pleasant, happy for dukkha); or
2. the form plainly does not fit the Pāli grammar or role (a noun for a person who is dukkhita, a person form for a
   thing, and similar clear mismatches); or
3. the English is meaningless at the dukkha word.

NOT failures: pain vs discomfort; "painful" vs "liable to pain" where either can be argued; a dukkha word that the
translator does not render in this line at all (abbreviation, merged line: that is counted elsewhere); how sukha or
any other word is rendered; style. When in doubt, pass.

## Output
Write a JSON list to the output file with ONLY the failed items:
`[{"id": "...", "condition": 1|2|3, "now": "the English words", "reason": "one short sentence"}]`
Write `[]` if none failed. Read every item; do not sample.
