# Loads a folder that uses plain imports without touching its code.
# It cleans up sys.modules afterwards, so same-named files in other folders don't clash.

import importlib
import sys
import threading
from pathlib import Path

_LOCK = threading.Lock()


def load_flat_module(folder, entry):
    folder = Path(folder).resolve()
    if not folder.is_dir():
        raise ImportError(f"Folder not found: {folder}")
    names = {p.stem for p in folder.glob("*.py")}
    with _LOCK:
        saved = {n: sys.modules.pop(n) for n in list(names) if n in sys.modules}
        sys.path.insert(0, str(folder))
        try:
            return importlib.import_module(entry)
        finally:
            sys.path.remove(str(folder))
            for n in names:
                sys.modules.pop(n, None)
            sys.modules.update(saved)
