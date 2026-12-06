import json
import os
from pathlib import Path
from typing import Any


def read_json_file(file_path: str | Path, default: list[Any] | None = None) -> list[Any]:
    path = Path(file_path)
    fallback = [] if default is None else default

    if not path.exists():
        write_json_file(path, fallback)
        return list(fallback)

    with path.open("r", encoding="utf-8") as f:
        content = f.read().strip()
        if not content:
            return list(fallback)
        return json.loads(content)


def write_json_file(file_path: str | Path, data: Any) -> None:
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_suffix(f"{path.suffix}.tmp")

    with temp_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())

    os.replace(temp_path, path)