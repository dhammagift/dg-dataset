# English grammar of the substituted lines (Claude, 2026-12-24)

- Scope: all 1,823 distinct edited lines behind the 3,164 substituted rows of `dataset_lines.csv`, read one by one
  by five Claude agents (`gr_01`–`gr_23`, rules in `GR_TASK.md`). Report only; nothing was edited.
- Controls: 46 planted broken lines (`controls.json`, ids #9000+), 2 per batch.
  - 9 of the 9 plainly ungrammatical controls ("an painful", "a an painful", "much pains", "pains ... arises",
    "what's impermanent are") were reported.
  - 37 controls only turned "pain" into "pains" or "is" into "are" after "all"; that is grammatical English, so by
    the task's rules they are not errors. 7 of them were reported anyway. These were weak controls, not misses.
- Result: 0 grammar errors in the dataset's substituted lines (16 reports, all of them planted controls).
- Noted, not errors of the substitution: `pli-tv-kd1:6.19.1` "this is noble truth of pain" and `an5.88:1.1`
  "of of gods" have the same slip in the received translation (Brahmali, Sujato).
