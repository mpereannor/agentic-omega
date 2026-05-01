class ExcelToolError(Exception):
    """Base exception for Excel tool operations."""


class WorkbookError(ExcelToolError):
    """Raised when workbook operations fail."""


class SheetError(ExcelToolError):
    """Raised when sheet operations fail."""


class DataError(ExcelToolError):
    """Raised when data operations fail."""


class ValidationError(ExcelToolError):
    """Raised when validation fails."""


class FormattingError(ExcelToolError):
    """Raised when formatting operations fail."""


class CalculationError(ExcelToolError):
    """Raised when formula calculations fail."""


class PivotError(ExcelToolError):
    """Raised when pivot table operations fail."""


class ChartError(ExcelToolError):
    """Raised when chart operations fail."""
