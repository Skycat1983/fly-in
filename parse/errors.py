"""Exceptions raised while parsing drone map files."""

# InputFormatError reports input that does not follow the map file format.


class InputFormatError(ValueError):
    """Report that a map file does not follow the required input format."""
