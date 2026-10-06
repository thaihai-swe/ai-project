"""Path ignore filter implementing multi-tier gitignore hierarchy and noise suppression."""

import re
from pathlib import Path


class PathIgnoreFilter:
    """Filters filesystem paths based on default exclusions, gitignore, and agentignore."""

    DEFAULT_IGNORED_DIRS: frozenset[str] = frozenset(
        {
            ".git",
            "node_modules",
            "__pycache__",
            ".venv",
            ".pytest_cache",
            ".ruff_cache",
            ".mypy_cache",
        }
    )

    DEFAULT_IGNORED_FILES: frozenset[str] = frozenset({".DS_Store"})

    def __init__(
        self,
        workspace_root: Path | str | None = None,
        custom_patterns: list[str] | None = None,
    ) -> None:
        """Initialize filter with workspace root and optional custom patterns."""
        self.workspace_root = (
            Path(workspace_root).resolve() if workspace_root else Path.cwd().resolve()
        )
        self.raw_patterns: list[str] = []
        self._compiled_rules: list[
            tuple[re.Pattern[str], bool, bool, re.Pattern[str] | None]
        ] = []

        # 1. Load repository .gitignore if present
        gitignore_path = self.workspace_root / ".gitignore"
        if gitignore_path.is_file():
            self._load_patterns_from_file(gitignore_path)

        # 2. Load .agent-harness/.agentignore if present
        agentignore_path = self.workspace_root / ".agent-harness" / ".agentignore"
        if agentignore_path.is_file():
            self._load_patterns_from_file(agentignore_path)

        # 3. Load programmatic custom patterns
        if custom_patterns:
            for pattern in custom_patterns:
                self.add_pattern(pattern)

    def _load_patterns_from_file(self, file_path: Path) -> None:
        """Read patterns from a file line by line."""
        try:
            content = file_path.read_text(encoding="utf-8")
            for line in content.splitlines():
                self.add_pattern(line)
        except OSError:
            pass

    def add_pattern(self, pattern: str) -> None:
        """Add and compile a single pattern rule."""
        rule = self._compile_rule(pattern)
        if rule is not None:
            self.raw_patterns.append(pattern)
            self._compiled_rules.append(rule)

    @staticmethod
    def _compile_rule(
        raw_pat: str,
    ) -> tuple[re.Pattern[str], bool, bool, re.Pattern[str] | None] | None:
        """Compile a gitignore pattern into regular expressions."""
        pat = raw_pat.rstrip("\r\n")
        if not pat or pat.startswith("#"):
            return None

        # Strip trailing unescaped whitespace
        if pat.endswith(" ") and not pat.endswith(r"\ "):
            pat = pat.rstrip(" ")

        is_negated = False
        if pat.startswith("!"):
            is_negated = True
            pat = pat[1:]
            if not pat:
                return None

        dir_only = False
        if pat.endswith("/"):
            dir_only = True
            pat = pat[:-1]
            if not pat:
                return None

        if pat.startswith("/"):
            anchored = True
            pat = pat[1:]
        elif "/" in pat:
            anchored = True
        else:
            anchored = False

        # Convert glob characters to regex
        idx = 0
        length = len(pat)
        parts: list[str] = []
        while idx < length:
            if pat[idx : idx + 3] == "/**":
                if idx + 3 == length:
                    parts.append("/.*")
                    idx += 3
                elif idx + 3 < length and pat[idx + 3] == "/":
                    parts.append("(?:/.*)?")
                    idx += 4
                else:
                    parts.append("/.*")
                    idx += 3
            elif pat[idx : idx + 2] == "**/":
                parts.append("(?:.*/)?")
                idx += 2
            elif pat[idx : idx + 2] == "**":
                parts.append(".*")
                idx += 2
            elif pat[idx] == "*":
                parts.append("[^/]*")
                idx += 1
            elif pat[idx] == "?":
                parts.append("[^/]")
                idx += 1
            elif pat[idx] in r"\.[]{}()+^$|":
                parts.append("\\" + pat[idx])
                idx += 1
            else:
                parts.append(pat[idx])
                idx += 1

        base_regex = "".join(parts)
        if anchored:
            pattern_str = f"^{base_regex}(?:/.*)?$"
            dir_parent_str = f"^{base_regex}/.*$"
        else:
            pattern_str = f"(?:^|/){base_regex}(?:/.*)?$"
            dir_parent_str = f"(?:^|/){base_regex}/.*$"

        return (
            re.compile(pattern_str),
            is_negated,
            dir_only,
            re.compile(dir_parent_str) if dir_only else None,
        )

    def is_ignored(self, path: Path | str, is_dir: bool = False) -> bool:
        """Check if path should be ignored according to defaults and loaded rules."""
        target = Path(path)

        # 1. Check default directory exclusions
        for part in target.parts:
            if part in self.DEFAULT_IGNORED_DIRS:
                return True

        # 2. Check default file exclusions
        if target.name in self.DEFAULT_IGNORED_FILES:
            return True

        # 3. Resolve relative path
        if target.is_absolute():
            try:
                rel = target.resolve().relative_to(self.workspace_root)
            except ValueError:
                # Target path is outside workspace root; inspect relative path as-is
                rel = target
        else:
            rel = target

        rel_str = rel.as_posix()
        if rel_str in (".", ""):
            return False

        # If is_dir is not specified, attempt detection on disk
        if not is_dir:
            full_path = target if target.is_absolute() else self.workspace_root / rel
            if full_path.exists() and full_path.is_dir():
                is_dir = True

        # 4. Evaluate compiled rules in sequence
        ignored = False
        for pattern_re, is_negated, dir_only, dir_parent_re in self._compiled_rules:
            if is_dir:
                if pattern_re.search(rel_str):
                    ignored = not is_negated
            else:
                if dir_only:
                    if dir_parent_re is not None and dir_parent_re.search(rel_str):
                        ignored = not is_negated
                else:
                    if pattern_re.search(rel_str):
                        ignored = not is_negated

        return ignored
