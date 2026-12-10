# Performance Basics

Measure before optimizing. `time.perf_counter` is appropriate for elapsed-duration measurements, while profilers identify functions that dominate runtime.

Choose an algorithm with suitable complexity before micro-optimizing Python syntax. Caching repeated pure computations can reduce latency when memory use is acceptable.
