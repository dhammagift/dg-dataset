# Pass / fail check of substituted lines (report only)

Each item: a Pāli line (`pali`), the received English translation (`en_original`, Sujato / Brahmali) and the same
line after substitution (`en_edited`), where the word(s) rendering dukkha (and sukha in the same line) were replaced by
a form of "pain" or "discomfort". `prev` / `next` are the neighbouring lines (Pāli + edited English) for context.
`n` = how many dataset lines share this exact pair.

Mark an item FAILED only if the substitution introduces a problem that is absent under the received rendering:
1. the line becomes meaningless;
2. it comes to contradict its own passage, or another passage of the Suttas or the Vinaya;
3. it needs a word other than "pain", "discomfort" or their derivatives (painful, uncomfortable, liable to pain,
   experiencing pain, painfulness, in pain, subject to pain, pain–discomfort, pain and discomfort, adverbs ...).

NOT a failure:
- any form of pain / discomfort, however unusual, if the line still makes sense (a new form is not an error);
- a difficulty that the received rendering avoids only by giving dukkha a second sense ("suffering" as a doctrinal
  "unsatisfactoriness", "stress" ...): the plain sense pain / discomfort is the test, not the received doctrine;
- a difficulty that comes from another term (not dukkha / sukha);
- style, register, awkward but meaningful English, a choice between pain and discomfort, a translator's error that
  the substitution did not create, part of speech not matching the Pāli.

Be strict about the three failure conditions and do not report anything else. When in doubt whether a line is
meaningless or contradictory, read it in context (prev / next) and say plainly what is false or senseless.

Output: a JSON list of FAILED items only: {"id", "reason": "one sentence: which condition and why"}. Empty list if none.
