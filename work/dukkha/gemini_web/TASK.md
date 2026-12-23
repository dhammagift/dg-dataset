# Task: check the term labels for dukkha (Pāli Canon dataset)

You get a JSONL file. Each line is one Pāli segment that contains the word dukkha (or a form or compound of it), where the
English translation (Bhikkhu Sujato, Suttas; Bhikkhu Brahmali, Vinaya) has no word for it: the translator left it out,
moved it into a neighbouring segment, abbreviated the passage, or there is no translation at all.

We do NOT translate these lines and we do NOT change the English. The translation is only a format; the Pāli is the
source. For each line we give only a LABEL: the replacement term for dukkha in the grammatical form the Pāli requires.
Your job: check every label and report only the ones that are wrong.

## Fields
- `id`: segment id; `pali`: the segment; `pali_prev`, `pali_next`: neighbouring segments (context only);
- `en`: the translator's English for this segment (may be empty);
- `words`: the dukkha word(s) in the segment; `grammar`: part of speech, case, number, what it refers to;
- `en_term`, `ru_term`: the current labels (English, Russian); `not_dukkha`: true if the word is not dukkha at all.

## Rules for the label
Why pain AND discomfort is not interpretation: dukkha is defined in the Suttas (MN 141:16, SN 48.36) as kāyikaṁ dukkhaṁ
kāyikaṁ asātaṁ, bodily pain, bodily discomfort. Discomfort is in the definition. English needs two words for the one
everyday Pāli word. Never "suffering", "stress", "unsatisfactory", "ill", "sick".

The label takes the part of speech dukkha has in the Pāli (not the translator's):
- noun → EN "pain" (body, illness, wounds, feeling, the four truths, fixed formulas: "origin of pain", "cessation of
  pain", "mass of pain", "end of pain", "all pain", "pleasure and pain"; results of deeds; ahitāya dukkhāya "for harm and
  pain") / "discomfort" only for the clearly mild (desire, worry, social life, sleeping or living uneasily).
  RU «боль» / «боль-дискомфорт» (results of deeds, ahitāya dukkhāya, saṁsāra in general, when unsure) / «дискомфорт».
- adjective, predicate of a thing (the eye, form, the aggregates, birth, old age, death, what is impermanent, the
  first-truth list) → EN "liable to pain"; RU «болезнен(ный/ная/ное/ные)», agreeing in gender and number, short form
  as predicate («глаз болезнен», «старость болезненна», «рождение болезненно»).
- adjective, attribute (dukkhā vedanā) or predicate of an experience (poverty, separation, debt) → EN "painful" /
  "uncomfortable"; RU «болезненный» / «дискомфортный».
- substantivized adjective (yaṁ dukkhaṁ, dukkhe) → EN "what is liable to pain"; RU «болезненное», «в болезненном».
- catechism pair dukkhaṁ vā sukhaṁ vā → EN "painful or pleasant"; answer "painful".
- dukkhadhamma → EN "subject to pain".
- adverb (dukkhaṁ viharati / seti) → EN "uncomfortably"; RU «дискомфортно».
- dukkhī / dukkhita → EN "experiencing pain" / "experiencing discomfort"; "uncomfortable" for the mild (grief, being
  upset: dukkhī dummano "uncomfortable and sad"); RU «испытывающий боль / боль-дискомфорт / дискомфорт» in agreement.
- compounds: tatpuruṣa → the noun ("mass of pain", "cessation of pain"); bahuvrīhi describing a thing → adjectival:
  bahudukkha "liable to much pain" (RU «многоболезненный»), dukkhavipāka "with a painful result", dukkhudraya "with a
  painful outcome"; appadukkhavihārī "living with little pain" (praise, DN 8) but "living in pain" where it is blame
  (AN 3.100, opposed to appamāṇavihārī): read the context.
- dukkhatā → "painfulness"; adukkhamasukha → "neither painful nor pleasant".
- number and case come from the Pāli: dukkhassa (sg.) "pain", dukkhāni / dukkhehi (pl.) "pains".
- sukha next to dukkha in a compound or pair: "pleasure" / "pleasant" (mild: "comfort").
- not dukkha at all (dukkaṭa, dukkara, dakkha, udukkhala, a misprint): not_dukkha must be true.
- A line can have several dukkha words: one label per word, in the same order as `words`.

## Check each line for
1. wrong word: the label is not for the dukkha word, or a dukkha word in `pali` is missing from `words`;
2. wrong part of speech, case or number against the Pāli;
3. wrong register (discomfort where the context is strong: hell, illness, results of deeds; or pain where it is
   clearly mild);
4. Russian form: gender, number, case, short vs long form; «болезненно» is correct as a neuter short adjective
   («рождение болезненно»), do not flag it as an adverb;
5. not_dukkha wrong.

Do not flag style. Do not suggest translating the line. Do not change anything that is right.

## Output
Only the lines that need a change, as a JSON list (nothing else):
[{"id": "...", "field": "en_term" | "ru_term" | "words" | "not_dukkha", "now": "current value", "fix": "corrected value",
  "why": "short reason"}]
One object per field to fix. If everything in the file is right, answer [].

## Where to save
Save the answer for each file to Google Drive, folder Dhamma.Gift/dataset/results
(https://drive.google.com/drive/folders/14NAD17RGDwgnR0OkT9QczTea1BKU6gNQ), as a file with the same number:
terms_01.jsonl → result_01.json. If you cannot write to Drive, put the answer into a Google Doc named result_01
(Export to Docs) and move it to that folder.
Work through parts/terms_01.jsonl … parts/terms_21.jsonl in order, one file per answer. After each file say
"done NN" and go on to the next one.
