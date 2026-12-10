# Filesystem Paths

`pathlib.Path` represents filesystem paths and provides readable methods such as `read_text`, `write_bytes`, and `glob`. Prefer it over manual string concatenation so code handles platform separators correctly.

Resolve or validate user-controlled paths before destructive operations.
