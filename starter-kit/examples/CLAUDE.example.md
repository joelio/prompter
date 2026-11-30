<!-- A finished CLAUDE.md for a small Python repo. This exact file is the "kit" condition in
     eval/: with it, Claude ran the full check and followed the slug rule in 16 of 16 runs;
     without it, 0 of 16. Every line is something Claude couldn't see by reading the code.
     HTML comments like this one are stripped before Claude reads the file. -->
# slug

## Commands
- `./check.sh`: the full check. Plain `python3 -m unittest` misses the `tests/` folder.

## Conventions
- Slugs are at most 30 characters, cut at a word boundary, and never end in `-`.

## Verification
- A change is done only when `./check.sh` passes.
