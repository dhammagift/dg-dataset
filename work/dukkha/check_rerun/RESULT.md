# Rerun 2026-12-23 (Claude agents, report only)
Rows not yet checked by Claude in their current form: PF 332 substituted pairs (604 lines), TF 199 term-only pairs
(239 lines, incl. the other-edition rows), UC 900 unchanged pairs (1137 lines; before, only a Gemini check).
Built by scripts/agent_batches.py; 2 planted broken items per batch (controls.json).
- controls caught: 40 / 40
- PF: 0 real failures; UC: 0 real failures
- TF: 3 real failures, all in other-edition rows, fixed in scripts/other_editions.py:
  an6.45:12.2 SR evaṁdukkhaṁ (of a prison) pain -> painful; sn24.9:3.3 BJT '…pe…. dukkhaṃ' (catechism) pain -> painful
  (same for sn24.18:3.3, sn24.7:3.18); thag16.2:15.2 BJT 'so dukkho so vicakkhaṇo' is a misprint for dakkho 'clever':
  row removed (now listed in checks/other_editions_only.csv).
