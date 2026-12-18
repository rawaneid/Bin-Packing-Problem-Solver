"""The unified interface: an algorithm is a name, a list of real parameters and one runner function."""
from __future__ import annotations

import inspect
from dataclasses import dataclass
from typing import Any, Callable, Optional


@dataclass(frozen=True)
class ParamSpec:
    """One parameter of the real implementation. The UI builds its widgets from these."""
    key: str                      # must equal the keyword argument of the real function
    label: str
    kind: str                     # int | float | bool | choice | optional_int | optional_float
    default: Any
    min: Any = None
    max: Any = None
    step: Any = None
    choices: tuple = ()
    help: str = ""
    depends_on: Optional[tuple] = None   # (other_key, value): widget disabled unless it matches
    toggle_label: str = ""               # optional_*: label of the on/off checkbox
    on_value: Any = None                 # optional_*: value offered when switched on and default is None


@dataclass(frozen=True)
class AlgorithmSpec:
    key: str
    label: str
    description: str
    params: tuple = ()
    # runner(items, capacity, params) -> SolverResult.  None while the algorithm is not connected.
    runner: Optional[Callable] = None
    unavailable_reason: str = ""

    @property
    def available(self):
        return self.runner is not None

    def defaults(self):
        return {p.key: p.default for p in self.params}


class AlgorithmUnavailable(RuntimeError):
    """Raised when someone tries to run an algorithm that is not connected yet."""


def default_of(func, name):
    """Default value of a keyword argument of the team's real function, so the GUI never repeats it."""
    return inspect.signature(func).parameters[name].default
