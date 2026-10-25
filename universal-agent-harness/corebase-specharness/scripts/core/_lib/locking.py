"""POSIX advisory sidecar locks for serialized read-modify-write operations."""
from contextlib import contextmanager
import fcntl
import hashlib
from pathlib import Path


@contextmanager
def locked(path):
    """Hold a stable exclusive sidecar lock across atomic replacement."""
    target = Path(path).resolve()
    root = next(
        (parent for parent in (target.parent, *target.parents)
         if (parent / "corebase-specharness/project/harness-config.yaml").is_file()),
        target.parent,
    )
    lock_dir = root / ".corebase-specharness/locks"
    lock_dir.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(str(target).encode("utf-8")).hexdigest()
    lock_path = lock_dir / f"{key}.lock"
    with lock_path.open("a+", encoding="utf-8") as handle:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


