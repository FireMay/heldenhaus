"""Fehler, deren Text für die Anzeige gedacht ist."""


class GameError(Exception):
    """Eine Aktion ist nicht erlaubt."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
