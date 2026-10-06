"""Domain exception raised when an edit target string is not found in a file."""


class EditTargetNotFoundError(ValueError):
    """Exception raised when the target substring for an edit is not found."""

    def __init__(self, file_path: str, old_string: str) -> None:
        self.file_path = file_path
        self.old_string = old_string
        super().__init__(
            f"Target string not found in '{file_path}': '{old_string[:50]}...'"
            if len(old_string) > 50
            else f"Target string not found in '{file_path}': '{old_string}'"
        )
