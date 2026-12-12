"""AISEval reference implementation (stdlib-only core)."""

from .score import score_snapshot
from .validate import validate_snapshot

__all__ = ["score_snapshot", "validate_snapshot", "__version__"]
__version__ = "0.1.0.dev0"
