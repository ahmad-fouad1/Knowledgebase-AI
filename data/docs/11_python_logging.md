# Python Logging

Use the `logging` module instead of printing diagnostics in reusable code. A logger has a level, handlers, and formatting configuration. Application entry points should configure logging; libraries should not configure global handlers.

Include identifiers and useful context in log records, but never write API keys or private prompts.
