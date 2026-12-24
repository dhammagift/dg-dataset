# Task: English grammar of the substituted lines (report only)

Each item: `pali`, the received English (`en_original`, Sujato / Brahmali) and the line after substitution
(`en_edited`), where the words for dukkha (and sukha in the same line) became a form of "pain" / "discomfort" /
"pleasure" / "pleasant". `n` = how many dataset lines share this exact edited line.

Report an item ONLY if the substitution made the English ungrammatical at or right around the changed words, e.g.:
- article: "a pain" where English needs no article or "an", "an painful", a missing or doubled article;
- number or agreement: "pains is", "the pain ... are", a verb or pronoun that no longer agrees;
- part of speech: an adjective left where a noun is needed or the reverse ("the painful of", "it is pain" where
  the sentence needs "painful" to stay grammatical);
- a word doubled or dropped by the edit ("pain pain", "liable to to"), broken punctuation or quotes at the edit.

NOT reportable: meaning, the choice of pain vs discomfort, "liable to pain" vs "painful", unusual but grammatical
English, style, anything the translator's own text already had (compare with `en_original`), anything away from the
changed words. When in doubt, do not report.

Output: write a JSON list of reported items only to the output file:
`[{"id": "...", "now": "the ungrammatical words", "fix": "the minimal grammatical fix", "why": "one short reason"}]`
Write `[]` if none. Read every item yourself; do not sample, do not write scripts that judge items.
