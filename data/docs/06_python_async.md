# Python Asyncio

`async def` creates a coroutine function. `await` suspends the current coroutine until another awaitable completes. `asyncio.run()` is the usual entry point for a top-level asynchronous program.

Concurrency with asyncio is cooperative; blocking CPU or network work should be moved to an executor or replaced with an asynchronous library.
