# Iterators and Generators

An iterator implements `__iter__` and `__next__`. A generator function uses `yield` to produce values lazily and automatically supplies iterator behavior.

Generators are useful for large streams because they avoid loading every result into memory at once.
