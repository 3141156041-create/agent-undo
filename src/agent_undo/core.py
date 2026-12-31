# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-0d186ee9-642dc228
"""Snapshot store: create / list / diff / restore / prune.

Pure local files, zero dependencies, no network. A snapshot copies the
tracked files of a target directory (or single file) into
``<store>/snapshots/<id>/files/...`` plus a ``manifest.json`` recording
time, absolute target path, per-file size and SHA-256.

Incremental: files unchanged since the previous snapshot of the same
target are hard-linked from it when the filesystem allows (falling back
to a copy), so repeat snapshots are cheap.

Ignored by default: .git, node_modules, __pycache__, virtualenvs and
other regenerable caches, *.pyc, .DS_Store, symlinks (never followed,
so a snapshot can never escape the target through a link), and files
larger than ``max_file_size`` (recorded as skipped, never silently).
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MiB

IGNORE_DIRS = frozenset({
    ".git", ".hg", ".svn", "node_modules", "__pycache__",
    ".venv", "venv", ".tox", ".mypy_cache", ".pytest_cache",
    ".next", ".cache", "target",
})
IGNORE_FILES = frozenset({".DS_Store", "Thumbs.db", "desktop.ini"})
IGNORE_SUFFIXES = (".pyc", ".pyo")


def default_store() -> Path:
    env = os.environ.get("AGENT_UNDO_HOME")
    return Path(env).expanduser() if env else Path.home() / ".agent-undo"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 256), b""):
            h.update(chunk)
    return h.hexdigest()


def _check_target_safe(target: Path, force: bool = False) -> None:
    resolved = target.resolve()
    if not force and (resolved == Path(resolved.anchor)
                      or resolved == Path.home().resolve()):
        raise ValueError(
            f"refusing to snapshot/restore {resolved} itself "
            "(filesystem root or home directory); pick a project "
            "folder, or pass --force if you really mean it")


@dataclass
class FileEntry:
    rel: str
    size: int
    sha256: str
    mtime: float

    def to_dict(self) -> dict:
        return {"rel": self.rel, "size": self.size,
                "sha256": self.sha256, "mtime": self.mtime}


@dataclass
class Snapshot:
    id: str
    created_at: str
    target: str
    label: str = ""
    is_file: bool = False
    max_file_size: int = DEFAULT_MAX_FILE_SIZE
    files: list[FileEntry] = field(default_factory=list)
    skipped: list[dict] = field(default_factory=list)
    reused: int = 0

    @property
    def total_size(self) -> int:
        return sum(f.size for f in self.files)

    def to_dict(self) -> dict:
        return {
            "id": self.id, "created_at": self.created_at,
            "target": self.target, "label": self.label,
            "is_file": self.is_file,
            "max_file_size": self.max_file_size,
            "files": [f.to_dict() for f in self.files],
            "skipped": self.skipped, "reused": self.reused,
            "file_count": len(self.files), "total_size": self.total_size,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Snapshot":
        return cls(
            id=data["id"], created_at=data["created_at"],
            target=data["target"], label=data.get("label", ""),
            is_file=bool(data.get("is_file", False)),
            max_file_size=int(data.get("max_file_size",
                                       DEFAULT_MAX_FILE_SIZE)),
            files=[FileEntry(**f) for f in data.get("files", [])],
            skipped=list(data.get("skipped", [])),
            reused=int(data.get("reused", 0)),
        )


def _scan(target: Path, max_file_size: int) -> tuple[list[FileEntry], list[dict]]:
    """Hash every tracked file under target (or target itself if a file)."""
    files: list[FileEntry] = []
    skipped: list[dict] = []

    def consider(path: Path, rel: str) -> None:
        if path.is_symlink():
            skipped.append({"rel": rel, "reason": "symlink", "size": 0})
            return
        size = path.stat().st_size
        if size > max_file_size:
            skipped.append({"rel": rel, "reason": "too_large", "size": size})
            return
        files.append(FileEntry(rel=rel, size=size, sha256=_sha256(path),
                               mtime=path.stat().st_mtime))

    if target.is_file() or target.is_symlink():
        consider(target, target.name)
        return files, skipped
    for root, dirs, names in os.walk(target):
        dirs[:] = sorted(d for d in dirs if d not in IGNORE_DIRS)
        # Never descend into symlinked directories.
        dirs[:] = [d for d in dirs
                    if not (Path(root) / d).is_symlink()]
        for name in sorted(names):
            if name in IGNORE_FILES or name.endswith(IGNORE_SUFFIXES):
                continue
            path = Path(root) / name
            consider(path, path.relative_to(target).as_posix())
    files.sort(key=lambda f: f.rel)
    return files, skipped


def _snapshots_dir(store: Path) -> Path:
    return Path(store) / "snapshots"


def list_snapshots(store: Path | None = None,
                   target: str | Path | None = None) -> list[Snapshot]:
    base = _snapshots_dir(store or default_store())
    if not base.is_dir():
        return []
    wanted = str(Path(target).expanduser().resolve()) if target else None
    out: list[Snapshot] = []
    for child in sorted(base.iterdir()):
        manifest = child / "manifest.json"
        if not manifest.is_file():
            continue
        try:
            snap = Snapshot.from_dict(
                json.loads(manifest.read_text(encoding="utf-8")))
        except (ValueError, KeyError, OSError):
            continue
        if wanted is None or snap.target == wanted:
            out.append(snap)
    out.sort(key=lambda s: (s.created_at, s.id))
    return out


def load_snapshot(snapshot_id: str,
                  store: Path | None = None) -> Snapshot:
    base = _snapshots_dir(store or default_store()) / snapshot_id
    manifest = base / "manifest.json"
    if not manifest.is_file():
        # Allow unambiguous id prefixes for convenience.
        matches = [s for s in list_snapshots(store)
                   if s.id.startswith(snapshot_id)]
        if len(matches) == 1:
            return matches[0]
        raise FileNotFoundError(f"no such snapshot: {snapshot_id}")
    return Snapshot.from_dict(json.loads(manifest.read_text(encoding="utf-8")))


def create_snapshot(target: str | Path, store: Path | None = None,
                    label: str = "",
                    max_file_size: int = DEFAULT_MAX_FILE_SIZE,
                    keep: int | None = None,
                    force: bool = False) -> Snapshot:
    target_path = Path(target).expanduser()
    if not target_path.exists() and not target_path.is_symlink():
        raise FileNotFoundError(f"no such path: {target}")
    target_path = target_path.resolve()
    _check_target_safe(target_path, force=force)
    store = Path(store) if store else default_store()

    now = datetime.now(timezone.utc)
    snap_id = now.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:6]
    dest = _snapshots_dir(store) / snap_id
    files_dir = dest / "files"
    files_dir.mkdir(parents=True, exist_ok=False)

    entries, skipped = _scan(target_path, max_file_size)

    # Incremental reuse from the newest previous snapshot of this target.
    previous = list_snapshots(store, target=target_path)
    prev_by_rel: dict[str, FileEntry] = {}
    prev_dir: Path | None = None
    if previous:
        prev = previous[-1]
        prev_by_rel = {f.rel: f for f in prev.files}
        prev_dir = _snapshots_dir(store) / prev.id / "files"

    reused = 0
    try:
        for entry in entries:
            out_path = files_dir / entry.rel
            out_path.parent.mkdir(parents=True, exist_ok=True)
            prev_entry = prev_by_rel.get(entry.rel)
            linked = False
            if (prev_dir is not None and prev_entry is not None
                    and prev_entry.sha256 == entry.sha256
                    and (prev_dir / entry.rel).is_file()):
                try:
                    os.link(prev_dir / entry.rel, out_path)
                    linked = True
                    reused += 1
                except OSError:
                    linked = False
            if not linked:
                src = (target_path if target_path.is_file()
                       else target_path / entry.rel)
                shutil.copy2(src, out_path)
    except BaseException:
        shutil.rmtree(dest, ignore_errors=True)
        raise

    snap = Snapshot(
        id=snap_id, created_at=now.isoformat(), target=str(target_path),
        label=label, is_file=target_path.is_file(),
        max_file_size=max_file_size, files=entries, skipped=skipped,
        reused=reused)
    (dest / "manifest.json").write_text(
        json.dumps(snap.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8")
    if keep is not None:
        prune(store=store, keep=keep, target=target_path)
    return snap


@dataclass
class Diff:
    snapshot_id: str
    target: str
    added: list[str] = field(default_factory=list)
    deleted: list[str] = field(default_factory=list)
    modified: list[str] = field(default_factory=list)
    unchanged: int = 0

    @property
    def clean(self) -> bool:
        return not (self.added or self.deleted or self.modified)

    def to_dict(self) -> dict:
        return {"snapshot_id": self.snapshot_id, "target": self.target,
                "added": self.added, "deleted": self.deleted,
                "modified": self.modified, "unchanged": self.unchanged,
                "clean": self.clean}


def diff_snapshot(snapshot_id: str, store: Path | None = None,
                  target: str | Path | None = None) -> Diff:
    snap = load_snapshot(snapshot_id, store)
    target_path = (Path(target).expanduser().resolve() if target
                   else Path(snap.target))
    if target_path.exists():
        current, _ = _scan(target_path, snap.max_file_size)
    else:
        current = []
    snap_by_rel = {f.rel: f.sha256 for f in snap.files}
    cur_by_rel = {f.rel: f.sha256 for f in current}
    return Diff(
        snapshot_id=snap.id, target=str(target_path),
        added=sorted(set(cur_by_rel) - set(snap_by_rel)),
        deleted=sorted(set(snap_by_rel) - set(cur_by_rel)),
        modified=sorted(rel for rel in set(snap_by_rel) & set(cur_by_rel)
                        if snap_by_rel[rel] != cur_by_rel[rel]),
        unchanged=sum(1 for rel in set(snap_by_rel) & set(cur_by_rel)
                      if snap_by_rel[rel] == cur_by_rel[rel]),
    )


def restore_snapshot(snapshot_id: str, store: Path | None = None,
                     target: str | Path | None = None,
                     make_backup: bool = True,
                     force: bool = False) -> dict:
    """Restore target to the snapshot; auto-snapshot current state first.

    Files added since the snapshot (and tracked by the ignore rules)
    are removed, so this is a true undo, not just an overwrite. Ignored
    directories (.git, node_modules, ...) are never touched.
    """
    store = Path(store) if store else default_store()
    snap = load_snapshot(snapshot_id, store)
    target_path = (Path(target).expanduser().resolve() if target
                   else Path(snap.target))
    _check_target_safe(target_path, force=force)

    backup_id = None
    if make_backup and target_path.exists():
        backup = create_snapshot(
            target_path, store=store,
            label=f"auto-before-restore-{snap.id}",
            max_file_size=snap.max_file_size, force=force)
        backup_id = backup.id

    diff = diff_snapshot(snap.id, store=store, target=target_path)
    files_dir = _snapshots_dir(store) / snap.id / "files"

    removed = 0
    if not snap.is_file:
        for rel in diff.added:
            victim = target_path / rel
            if victim.is_file() and not victim.is_symlink():
                victim.unlink()
                removed += 1
    restored = 0
    for entry in snap.files:
        src = files_dir / entry.rel
        dst = target_path if snap.is_file else target_path / entry.rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.is_symlink():
            dst.unlink()
        shutil.copy2(src, dst)
        restored += 1
    # Prune directories left empty by removing added files.
    if not snap.is_file and target_path.is_dir():
        for root, dirs, _names in os.walk(target_path, topdown=False):
            for d in dirs:
                if d in IGNORE_DIRS:
                    continue
                path = Path(root) / d
                if path.is_dir() and not path.is_symlink() \
                        and not any(path.iterdir()):
                    path.rmdir()
    return {"snapshot_id": snap.id, "target": str(target_path),
            "restored": restored, "removed_added": removed,
            "backup_id": backup_id}


def delete_snapshot(snapshot_id: str, store: Path | None = None) -> Snapshot:
    store = Path(store) if store else default_store()
    snap = load_snapshot(snapshot_id, store)
    shutil.rmtree(_snapshots_dir(store) / snap.id)
    return snap


def prune(store: Path | None = None, keep: int = 10,
          target: str | Path | None = None) -> list[str]:
    """Keep only the newest ``keep`` snapshots (per target if given,
    otherwise per target across the whole store)."""
    if keep < 0:
        raise ValueError("keep must be >= 0")
    store = Path(store) if store else default_store()
    if target is not None:
        groups = [list_snapshots(store, target=target)]
    else:
        by_target: dict[str, list[Snapshot]] = {}
        for snap in list_snapshots(store):
            by_target.setdefault(snap.target, []).append(snap)
        groups = list(by_target.values())
    deleted: list[str] = []
    for group in groups:
        excess = group[:-keep] if keep else group
        for snap in excess:
            delete_snapshot(snap.id, store=store)
            deleted.append(snap.id)
    return deleted
