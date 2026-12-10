# Python RAG Dataset — Questions and Suggested Answers

This evaluation set is based on the 20 expanded topic files in `docs/`. Answers are suggested reference answers, not a substitute for checking the retrieved excerpts.

## Dataset coverage

- 43 questions total.
- 30 single-topic answerable questions.
- 5 multi-document questions.
- 3 follow-up questions with explicit prior context.
- 2 ambiguous questions that should trigger clarification.
- 3 unanswerable questions that should trigger an evidence-based abstention.

## Questions and suggested answers

### Q001 — Answerable

**Question:** What does a Python function return if it reaches the end without a return statement?

**Suggested answer:** It returns `None`.

**Source file(s):** `01_python_functions.md`

### Q002 — Answerable

**Question:** What is the difference between a parameter and an argument?

**Suggested answer:** A parameter is a name in a function definition; an argument is the value supplied by the caller.

**Source file(s):** `01_python_functions.md`

### Q003 — Answerable

**Question:** Why should a mutable default argument such as an empty list usually be avoided?

**Suggested answer:** Default expressions are evaluated once when the function is defined, so the same mutable object can be shared across calls. Use `None` and create a new list inside the function.

**Source file(s):** `01_python_functions.md`

### Q004 — Answerable

**Question:** What does the `if __name__ == "__main__"` guard do?

**Suggested answer:** It runs the guarded block when the file is executed as the main program, but not when it is imported as a module.

**Source file(s):** `02_python_modules.md`

### Q005 — Answerable

**Question:** What can cause a circular import, and how can it be reduced?

**Suggested answer:** Circular imports occur when modules depend on each other during initialization. Move shared definitions to a third module or restructure responsibilities.

**Source file(s):** `02_python_modules.md`

### Q006 — Answerable

**Question:** What is the role of `self` in an instance method?

**Suggested answer:** `self` is the conventional first parameter that refers to the instance on which the method was called. Python supplies that instance automatically for a bound method call.

**Source file(s):** `03_python_classes.md`

### Q007 — Answerable

**Question:** When is composition often preferable to inheritance?

**Suggested answer:** Composition is often simpler when objects merely collaborate and the subtype does not genuinely satisfy the parent class contract.

**Source file(s):** `03_python_classes.md`

### Q008 — Answerable

**Question:** When should code raise `ValueError` rather than `TypeError`?

**Suggested answer:** Raise `ValueError` when an argument has an acceptable type but an invalid value. Raise `TypeError` when the object has an inappropriate type.

**Source file(s):** `04_python_exceptions.md`

### Q009 — Answerable

**Question:** What is the purpose of a `finally` block?

**Suggested answer:** A `finally` block runs whether or not an exception occurred and is commonly used for cleanup.

**Source file(s):** `04_python_exceptions.md`

### Q010 — Answerable

**Question:** Why is `with open(...)` safer than manually opening and closing a file?

**Suggested answer:** File objects are context managers. The `with` statement ensures the file is closed when the block exits, including when reading or writing raises an exception.

**Source file(s):** `05_python_context_managers.md`

### Q011 — Answerable

**Question:** What are the two common ways to create a custom context manager?

**Suggested answer:** Implement the `__enter__` and `__exit__` methods in a class, or use `contextlib.contextmanager` around a generator function.

**Source file(s):** `05_python_context_managers.md`

### Q012 — Answerable

**Question:** Does declaring a function with `async def` make its body run immediately when called?

**Suggested answer:** No. Calling an `async def` function creates a coroutine object; it does not run the coroutine to completion. It must be awaited or scheduled.

**Source file(s):** `06_python_async.md`

### Q013 — Answerable

**Question:** Why can blocking I/O hurt an asyncio application?

**Suggested answer:** A blocking call prevents the event loop from serving other tasks until it returns. Use an asynchronous library or move blocking work to an executor.

**Source file(s):** `06_python_async.md`

### Q014 — Answerable

**Question:** What exception signals that an iterator has no more values?

**Suggested answer:** `StopIteration` signals that an iterator is exhausted.

**Source file(s):** `07_python_iterators.md`

### Q015 — Answerable

**Question:** Why can a generator use less memory than building a list?

**Suggested answer:** A generator produces values lazily, one at a time, rather than storing the entire result sequence in memory.

**Source file(s):** `07_python_iterators.md`

### Q016 — Answerable

**Question:** Why should a dataclass use `field(default_factory=list)` for a list field?

**Suggested answer:** The factory creates a fresh list for each instance, avoiding a shared mutable default.

**Source file(s):** `08_python_dataclasses.md`

### Q017 — Answerable

**Question:** Does `frozen=True` make every object stored inside a dataclass deeply immutable?

**Suggested answer:** No. Freezing prevents ordinary reassignment of dataclass fields, but a mutable object stored in a field can still be mutated internally.

**Source file(s):** `08_python_dataclasses.md`

### Q018 — Answerable

**Question:** Do Python type hints automatically validate data received from an API?

**Suggested answer:** No. Ordinary annotations are not automatically enforced at runtime. External data should be validated explicitly.

**Source file(s):** `09_python_typing.md`

### Q019 — Answerable

**Question:** What does `str | None` mean in modern Python typing?

**Suggested answer:** It describes a value that may be either a string or `None`; this union syntax is available in Python 3.10 and later.

**Source file(s):** `09_python_typing.md`

### Q020 — Answerable

**Question:** Why should unit tests mock external services at the boundary?

**Suggested answer:** Mocking external services helps keep unit tests deterministic and independent of network availability or external system state.

**Source file(s):** `10_python_testing.md`

### Q021 — Answerable

**Question:** What is the difference between a logger and a handler?

**Suggested answer:** A logger creates log records; handlers determine where those records are sent, such as a console or file.

**Source file(s):** `11_python_logging.md`

### Q022 — Answerable

**Question:** Which exception should be handled when `json.loads()` receives malformed JSON?

**Suggested answer:** Malformed JSON raises `json.JSONDecodeError`, which can be caught at the input boundary to provide a clear validation message.

**Source file(s):** `12_python_json.md`

### Q023 — Answerable

**Question:** Why should a RAG application validate a user-supplied file path after resolving it?

**Suggested answer:** It should ensure the resolved path remains inside the intended storage directory and prevent path traversal outside that area.

**Source file(s):** `13_python_paths.md;20_python_security.md`

### Q024 — Answerable

**Question:** Why should an HTTP client use bounded retries and timeouts?

**Suggested answer:** Timeouts prevent requests from waiting indefinitely, while bounded retries limit repeated attempts. Retries should also respect whether the operation is safe to repeat.

**Source file(s):** `14_python_http.md`

### Q025 — Answerable

**Question:** Where should API keys be stored instead of being committed to source code?

**Suggested answer:** They should be supplied through environment-based configuration or a dedicated secret manager, and kept out of source code and logs.

**Source file(s):** `15_python_environment.md;20_python_security.md`

### Q026 — Answerable

**Question:** Why should CLI argument parsing happen in the executable entry point?

**Suggested answer:** It keeps command-line concerns separate from reusable application functions, which can then be called by tests or a GUI.

**Source file(s):** `16_python_cli.md`

### Q027 — Answerable

**Question:** What is the difference between `copy.copy()` and `copy.deepcopy()`?

**Suggested answer:** A shallow copy creates a new outer object but retains references to nested objects. A deep copy recursively copies nested objects when possible.

**Source file(s):** `17_python_memory.md`

### Q028 — Answerable

**Question:** Which tool should be used to measure elapsed time, and what should be done before optimization?

**Suggested answer:** Use `time.perf_counter()` to measure elapsed duration. Measure representative behavior and profile the application before optimizing.

**Source file(s):** `18_python_performance.md`

### Q029 — Answerable

**Question:** What is the purpose of a virtual environment?

**Suggested answer:** It isolates a project’s Python dependencies from other projects and from the global Python installation.

**Source file(s):** `19_python_packages.md`

### Q030 — Answerable

**Question:** Why is `eval()` unsafe for untrusted input?

**Suggested answer:** `eval()` evaluates Python expressions, so untrusted input could execute unintended code. Use constrained formats such as JSON and validate the parsed data.

**Source file(s):** `20_python_security.md`

### Q031 — Multi Document

**Question:** A service reads an API key from an environment variable and sends an HTTP request. What practices should it follow?

**Suggested answer:** Read the key through configuration at the application boundary, pass configuration explicitly, never log or commit the key, use HTTPS, set timeouts, check response status, and apply bounded retries only when repeating the operation is safe.

**Source file(s):** `14_python_http.md;15_python_environment.md;20_python_security.md`

### Q032 — Multi Document

**Question:** A command-line tool indexes documents and writes a JSON report. Which topics guide the design?

**Suggested answer:** Use `argparse` for CLI arguments, keep parsing in the entry point, use `pathlib` for paths, use `json.dump()` for the report, validate external inputs, and return a non-zero exit code on failure.

**Source file(s):** `12_python_json.md;13_python_paths.md;16_python_cli.md;20_python_security.md`

### Q033 — Multi Document

**Question:** A project has multiple modules, reusable classes, and shared configuration. How should it organize these parts?

**Suggested answer:** Group related modules in packages, use clear import paths, keep startup logic in an entry point, define cohesive classes, and read deployment configuration at the application boundary before passing it into components.

**Source file(s):** `02_python_modules.md;03_python_classes.md;15_python_environment.md;19_python_packages.md`

### Q034 — Multi Document

**Question:** A data-processing program handles a very large file and is slow. Which techniques from the knowledge base are relevant?

**Suggested answer:** Use an iterator or generator to process values lazily and reduce peak memory. Measure elapsed time with `time.perf_counter()`, profile representative workloads, and optimize the algorithm or cache repeated pure computations only when measurement supports it.

**Source file(s):** `07_python_iterators.md;17_python_memory.md;18_python_performance.md`

### Q035 — Multi Document

**Question:** How can an application ensure that a resource is cleaned up even when an error occurs, and how should that error be handled?

**Suggested answer:** Use a context manager such as `with` to centralize cleanup. Catch specific expected exceptions, use `finally` when appropriate, and re-raise or translate errors rather than silently ignoring them.

**Source file(s):** `04_python_exceptions.md;05_python_context_managers.md`

### Q036 — Follow Up

**Question:** Follow-up context: the previous question asked how to make a list field safe in a dataclass. Why is the factory important?

**Suggested answer:** Because the factory creates a separate list for each instance, preventing different instances from sharing the same mutable default list.

**Source file(s):** `08_python_dataclasses.md`

### Q037 — Follow Up

**Question:** Follow-up context: we discussed a coroutine that waits for an HTTP response. What should limit how long it waits?

**Suggested answer:** It should use an explicit timeout. The HTTP client should also handle connection failures and use bounded retries only when safe.

**Source file(s):** `06_python_async.md;14_python_http.md`

### Q038 — Follow Up

**Question:** Follow-up context: we discussed a shallow copy of a nested dictionary. Will editing a nested list necessarily be isolated from the original?

**Suggested answer:** No. A shallow copy retains references to nested objects, so mutating a nested list may also be visible through the original. Use a deep copy when nested mutable data must be duplicated.

**Source file(s):** `17_python_memory.md`

### Q039 — Ambiguous

**Question:** How do I make it faster?

**Suggested answer:** Please clarify what “it” refers to: a slow algorithm, repeated function calls, large-data processing, or network/I/O waiting. The relevant guidance differs; the knowledge base discusses profiling, caching, generators, and asyncio for different bottlenecks.

**Source file(s):** `18_python_performance.md;07_python_iterators.md;06_python_async.md`

### Q040 — Ambiguous

**Question:** How should I handle errors?

**Suggested answer:** Please clarify whether you mean errors in a function, an HTTP request, JSON parsing, file access, or a command-line application. Each has a different failure-handling pattern in the knowledge base.

**Source file(s):** `04_python_exceptions.md;12_python_json.md;13_python_paths.md;14_python_http.md;16_python_cli.md`

### Q041 — Unanswerable

**Question:** What is the recommended way to build a Django REST API with authentication?

**Suggested answer:** The provided knowledge base does not contain Django or Django REST Framework guidance, so it cannot support a reliable answer. The system should abstain or request an appropriate documentation source.

**Source file(s):** `Not covered by the current 20 topic files.`

### Q042 — Unanswerable

**Question:** Which SQL database engine is fastest for our production workload?

**Suggested answer:** The knowledge base does not compare database engines or contain workload benchmarks. More information and a dedicated benchmark are required; the system should not guess.

**Source file(s):** `Not covered by the current 20 topic files.`

### Q043 — Unanswerable

**Question:** What are the exact licensing obligations for every third-party package in our project?

**Suggested answer:** The knowledge base recommends reviewing dependencies but does not contain the project dependency list or license texts. The system should request those sources rather than invent obligations.

**Source file(s):** `19_python_packages.md mentions dependency review but does not specify licenses.`
