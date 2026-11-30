"""Tree-sitter grammar for ROS interface definitions."""

from importlib.resources import files as _files

from ._binding import language

_queries = _files(__package__) / "queries"
HIGHLIGHTS_QUERY = (_queries / "highlights.scm").read_text(encoding="utf-8")
TAGS_QUERY = (_queries / "tags.scm").read_text(encoding="utf-8")
TEXTOBJECTS_QUERY = (_queries / "textobjects.scm").read_text(encoding="utf-8")

__all__ = ["HIGHLIGHTS_QUERY", "TAGS_QUERY", "TEXTOBJECTS_QUERY", "language"]
