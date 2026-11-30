"""Turn titles into URL slugs."""
import re


def slugify(title):
    """Return a URL-safe slug for a title."""
    slug = re.sub(r"[^A-Za-z0-9]", "-", title.strip())
    return slug
