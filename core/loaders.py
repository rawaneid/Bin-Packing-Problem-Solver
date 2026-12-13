"""Import a team folder that uses flat imports without touching its code.

memetic_algorithm/ does `from local_search import ...` (a flat import).
That works only when the folder itself is on sys.path. Another team (the GA team)
will very likely have files with the same names (fitness.py, chromosome.py, ...),
and two flat modules with the same name cannot live in sys.modules together.

`load_flat_module` therefore puts the folder on sys.path only while importing, keeps the
module object we asked for, and then removes the folder's flat module names from
sys.modules again, so the next team's folder can be loaded without any clash.
The loaded module keeps working because it already holds references to its helpers.
"""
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
