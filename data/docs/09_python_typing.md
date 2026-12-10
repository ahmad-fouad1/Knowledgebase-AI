# Python Type Hints

Type hints describe expected types for tools and readers. `list[str]` describes a list of strings, while `str | None` describes either a string or `None` in modern Python.

Static checkers such as mypy can detect mismatches before runtime, but annotations do not automatically validate incoming data.
