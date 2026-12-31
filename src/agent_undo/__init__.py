"""agent-undo: safety fuse for AI agents.

Snapshot before the agent works, judge dangerous commands before they
run, undo in one step when it goes wrong. Zero dependencies, purely
local, and ``check`` never executes the command it judges.
"""

__version__ = "0.2.0"

from .core import (  # noqa: E402,F401
    Diff, Snapshot, create_snapshot, delete_snapshot, diff_snapshot,
    list_snapshots, load_snapshot, prune, restore_snapshot,
)
from .danger import Assessment, Finding, check_command  # noqa: E402,F401
