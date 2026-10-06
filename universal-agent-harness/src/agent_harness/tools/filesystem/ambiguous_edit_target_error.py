"""Domain exception raised when an edit target string has multiple matches."""


class AmbiguousEditTargetError(ValueError):
    """Exception raised when an edit target string occurs multiple times without replace_all."""

    def __init__(self, file_path: str, old_string: str, count: int) -> None:
        self.file_path = file_path
        self.old_string = old_string
        self.count = count
        super().__init__(
            f"Target string found {count} times in '{file_path}'. Set replace_all=True or provide more context."
        )
