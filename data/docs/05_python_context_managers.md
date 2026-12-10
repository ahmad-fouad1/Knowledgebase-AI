# Context Managers

The `with` statement manages setup and cleanup. File objects are context managers, so `with open(path) as handle:` closes the file even when reading raises an exception.

Custom context managers can implement `__enter__` and `__exit__`, or use `contextlib.contextmanager` around a generator.
