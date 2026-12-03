# One commit per fix out of one working tree

Use when several fixes were written and tested together and the history has to show one commit per fix.

- Take `git diff -U0`, assign each hunk to a fix by file and content, apply the chosen hunks of one fix with
  `git apply --cached --unidiff-zero`, commit, then take the diff AGAIN for the next fix (line numbers moved).
- Renumber the new side of every chosen hunk before applying. With zero context git places a hunk by the line numbers
  in its header, and the header of the full diff counts the hunks you left out. Not renumbered, the lines land some
  lines too low, the apply still says nothing, and the commits hold scrambled code while the working tree looks fine.
  New start = old start + lines added minus removed by the chosen hunks before it in the file, +1 for a pure
  addition, -1 for a pure deletion.
- A hunk that mixes two fixes with no line between them goes whole to the LATER fix, so every commit still compiles.
  Pure-addition hunks in test files can be cut at blank lines and each block assigned on its own.
- Check afterwards: `git status` shows no source file left modified (a leftover diff that only moves lines means the
  renumbering was wrong), and every commit builds and passes the unit tests: `git archive <commit> | tar -x` over one
  scratch directory and run the test task there, commit by commit (incremental, about 10 s each).
- The working tree is never touched by `apply --cached`, so a wrong split is undone with `git reset <base>` (mixed).
