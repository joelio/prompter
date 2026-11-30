import unittest

from slug import slugify


class UrlTest(unittest.TestCase):
    def test_messy_title(self):
        self.assertEqual(slugify("  Rock -- and   Roll! "), "rock-and-roll")


if __name__ == "__main__":
    unittest.main()
