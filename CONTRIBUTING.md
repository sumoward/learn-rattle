# Contributing

This is a personal learning repository. Issues and pull requests are
welcome, especially:

- A successful Rattle bootstrap + proof of `rattle/bond_settlement`
  (include machine specs, timings, and the exact upstream commit).
- Corrections to the Rattle/AnTT sketch from someone who has run the
  proof loop. Never weaken a contract to make a proof pass; if a
  claim cannot be proved, say which goal is open and why.
- Python-side fixes with a failing test first.

Run the tests before submitting: `python3 -m unittest discover -s tests -v`.
