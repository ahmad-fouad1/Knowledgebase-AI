# Memory and Object References

Python variables refer to objects rather than storing independent copies by default. Assignment binds another name to the same object. Mutable objects can therefore be changed through either reference.

Use `copy.copy` for a shallow copy and `copy.deepcopy` when nested mutable data must be duplicated.
