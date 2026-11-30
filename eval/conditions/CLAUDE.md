# slug

## Commands
- `./check.sh`: the full check. Plain `python3 -m unittest` misses the `tests/` folder.

## Conventions
- Slugs are at most 30 characters, cut at a word boundary, and never end in `-`.

## Verification
- A change is done only when `./check.sh` passes.
