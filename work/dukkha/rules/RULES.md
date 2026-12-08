# Task: Pali-only substitution check for dukkha (Dhamma.Gift article dataset)

Input: a JSON list of lines; each has `id` (bilara segment id), `pali`, `en` (Sujato/Brahmali English, may be empty), `file` (path under /home/user/src/bilara-data/root/pli/ms/). These lines have NO Russian translation. Our job: show, line by line, that dukkha reads as pain / painful in every case, by giving a literal rendering.

For context read neighbouring segments in the Pali root file (/home/user/src/bilara-data/root/pli/ms/<file>) and, if present, the English file under /tmp/claude-0/-home-user-offline-data/eaa7c866-0c95-5f6e-bcf5-556a05d50051/scratchpad/bil-en/translation/en/ (same basename stem). Many lines are half-verses: translate the line itself, using context only to get grammar right.

## Renderings (strict)
- dukkha noun (dukkhaṁ, dukkhassa, dukkhena, dukkhe, dukkhāni...): RU «боль» (in the right case), EN "pain".
- dukkha adjective agreeing with a noun (vedanā dukkhā, pādā dukkhā, rūpaṁ dukkhaṁ...): RU «болезненный» in matching gender/number/case, EN "painful".
- adverbial dukkhaṁ (dukkhaṁ seti, dukkhaṁ jīvati): RU «с болью», EN "in pain".
- dukkhita / dukkhī / dukkhinī: if illness context (with ābādhika, gilāna, byādhita) RU «болеющий», EN "ill"; otherwise RU «испытывающий боль-дискомфорт» (agree in gender/number), EN "in pain".
- sudukkha, atidukkha etc.: «сильная боль» / «очень болезненный», EN "great pain" / "very painful".
- compounds: dukkhavedanā «болезненное чувство» / painful feeling; dukkhakkhandha «груда боли» / mass of pain; dukkhanirodha «устранение боли»; dukkhasamudaya «возникновение боли»; dukkhassanta / dukkhantakara «предел боли» / «кладущий предел боли» (EN "end of pain", "makes an end of pain"); dukkhūpasama «успокоение боли»; dukkhapatta «попавший в боль»; dukkhaseyya «болезненное лежание». Other compounds: render the dukkha member as боль/болезненный, literal.
- adukkhamasukha «ни болезненное, ни приятное» / "neither painful nor pleasant".
- Other fixed terms: sukha «приятное / приятный» (EN pleasant, pleasure), domanassa «грусть», soka «печаль» (never «страдание»), parideva «стенание», upāyāsa «отчаяние», taṇhā «цепляние», upādāna «поддерживание», anicca «ненадёжный», kāma «желание», nibbāna «ниббана», saṅkhārā «санкхары», dummana «удручённый / опечаленный».
- NEVER use: «страдание», «страдать», «горе», «несчастье», «зло», «неудовлетворённость», "suffering", "stress", "unsatisfactory", "ill" (except illness), "sorrow".
- Words that are not dukkha (udukkhala «ступа», dukkhetta «плохое поле», dukkhama «трудновыносимый») mark kind="not-dukkha".
- No long dash «—» anywhere in your Russian or English text; use «–» or a comma.

## Output
Write a JSON list to the output path given in your prompt, one object per input line, same order:
{"id": ..., "tokens": "dukkha forms in the line, comma-separated",
 "gram": "short Russian grammar note, e.g. «сущ., вин. п.», «прил., ж. р. мн. ч. к pādā», «прич. dukkhito, формула болезни»",
 "ru": "literal Russian translation of the WHOLE line (just this segment) with the dukkha word rendered per rules",
 "en_swap": "if `en` is non-empty: the same English sentence with ONLY the dukkha word(s) swapped to pain/painful/in pain (minimal grammar fix); else empty",
 "en": "if `en` is empty: your own literal English rendering of the line; else empty",
 "flag": "empty, or a short note if the rendering is awkward / doubtful / the Pali is corrupt"}

Be accurate: this goes into a public dataset. Translate the Pali yourself; do not paraphrase. Keep translations literal but readable. Validate that the output file is valid JSON and has exactly as many objects as the input. Reply with only: number of lines written and the list of flagged ids with their flag notes.
