# Python Exceptions

Use `try` and `except` to handle expected failures. Catch specific exception types rather than using a broad `except` that can hide programming errors. `finally` runs whether an exception occurs or not.

Raise `ValueError` for an invalid value and `TypeError` when an object has an inappropriate type. Add context with `raise NewError(...) from exc` when translating errors.
