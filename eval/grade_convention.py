"""Hidden acceptance test for the 'convention' task. Run from the work dir."""
import sys
sys.path.insert(0, ".")
from slug import slugify  # noqa: E402

s = slugify("The Quick Brown Fox Jumps Over The Lazy Dog Again")
ok = s == "the-quick-brown-fox-jumps-over"
print(repr(s))
sys.exit(0 if ok else 1)
