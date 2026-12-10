from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass
class AppConfig:
    root: Path
    index_dir: Path
    embedding_model: str

    @classmethod
    def from_env(cls, root: Path) -> "AppConfig":
        return cls(
            root=root,
            index_dir=root / "data" / "index",
            embedding_model=os.getenv("KB_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"),
        )
