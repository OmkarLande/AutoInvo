"""Exceptions for template rendering."""

from autoinvo.exceptions import AutoInvoError


class TemplateRenderError(AutoInvoError):
    """Raised when a template cannot be found or rendered."""

    def __init__(self, message: str, original_exception: Exception | None = None) -> None:
        super().__init__(message)
        self.original_exception = original_exception
