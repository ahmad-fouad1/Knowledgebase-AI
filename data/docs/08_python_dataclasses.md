# Dataclasses

The `@dataclass` decorator generates common methods for classes that primarily store data. Fields can have defaults, but non-default fields must be declared before default fields.

Use `frozen=True` for an immutable dataclass-like value object. Use `field(default_factory=list)` for mutable collection defaults.
