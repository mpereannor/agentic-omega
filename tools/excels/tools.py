import json
import logging
from collections.abc import Sequence
from contextvars import ContextVar, Token
from dataclasses import replace
from pathlib import Path
from typing import Any, Annotated, Literal

from agents import function_tool
from openpyxl import load_workbook
from pydantic import BaseModel, ConfigDict, Field

from .calculations import apply_formula as apply_formula_impl
from .cell_validation import get_all_validation_ranges
from .chart import create_chart_in_sheet as create_chart_impl
from .data import read_excel_range_with_metadata, write_data
from .exceptions import (
    CalculationError,
    ChartError,
    DataError,
    FormattingError,
    PivotError,
    SheetError,
    ValidationError,
    WorkbookError,
)
from .formatting import format_range as format_range_impl
from .pivot import create_pivot_table as create_pivot_table_impl
from .sheet import (
    copy_range_operation,
    copy_sheet,
    delete_cols,
    delete_range_operation,
    delete_rows,
    delete_sheet,
    get_merged_ranges,
    insert_cols,
    insert_row,
    merge_range,
    rename_sheet,
    unmerge_range,
)
from .tables import create_excel_table as create_table_impl
from .validation import (
    validate_formula_in_cell_operation as validate_formula_impl,
    validate_range_in_sheet_operation as validate_range_impl,
)
from .workbook import (
    create_sheet as create_worksheet_impl,
    create_workbook as create_workbook_impl,
    get_workbook_info,
)


__all__ = [
    "apply_formula",
    "validate_formula_syntax",
    "format_range",
    "read_data_from_excel",
    "write_data_to_excel",
    "create_workbook",
    "create_worksheet",
    "create_chart",
    "create_pivot_table",
    "create_table",
    "copy_worksheet",
    "delete_worksheet",
    "rename_worksheet",
    "get_workbook_metadata",
    "merge_cells",
    "unmerge_cells",
    "get_merged_cells",
    "copy_range",
    "delete_range",
    "validate_excel_range",
    "get_data_validation_info",
    "insert_rows",
    "insert_columns",
    "delete_sheet_rows",
    "delete_sheet_columns",
]


logger = logging.getLogger(__name__)
ALLOWED_WORKBOOK_PATHS: tuple[str, ...] = ()
SCOPED_ALLOWED_WORKBOOK_PATHS: ContextVar[tuple[str, ...]] = ContextVar(
    "scoped_allowed_workbook_paths",
    default=(),
)

CellValue = str | int | float | bool
ConditionalFormatType = Literal[
    "cell_is",
    "color_scale",
    "data_bar",
    "formula",
    "icon_set",
]
ThresholdValue = str | int | float


class FormatProtectionOptions(BaseModel):
    """Worksheet protection flags supported by `format_range`."""

    model_config = ConfigDict(extra="forbid")

    locked: Annotated[
        bool | None,
        Field(
            default=None,
            description="Whether cells stay locked when worksheet protection is enabled.",
        ),
    ]
    hidden: Annotated[
        bool | None,
        Field(
            default=None,
            description="Whether formulas are hidden when worksheet protection is enabled.",
        ),
    ]


class ConditionalFormatFillOptions(BaseModel):
    """Solid-fill settings for supported conditional-format rules."""

    model_config = ConfigDict(extra="forbid")

    fg_color: Annotated[
        str,
        Field(
            ...,
            description="Hex RGB fill color such as `FFC7CE` or `C7CE`.",
        ),
    ]


class ConditionalFormatOptions(BaseModel):
    """Strict conditional-format options accepted by `format_range`."""

    model_config = ConfigDict(extra="forbid")

    type: Annotated[
        ConditionalFormatType,
        Field(
            ...,
            description="Rule type: `cell_is`, `color_scale`, `data_bar`, `formula`, or `icon_set`.",
        ),
    ]
    operator: Annotated[
        str | None,
        Field(
            default=None,
            description="Comparison operator used by `cell_is` rules.",
        ),
    ]
    formula: Annotated[
        list[str] | None,
        Field(
            default=None,
            description="Formula expressions used by `cell_is` and `formula` rules.",
        ),
    ]
    stop_if_true: Annotated[
        bool | None,
        Field(
            default=None,
            description="Whether later conditional-format rules stop after a match.",
        ),
    ]
    fill: Annotated[
        ConditionalFormatFillOptions | None,
        Field(
            default=None,
            description="Solid fill settings used by `cell_is` and `formula` rules.",
        ),
    ]
    start_type: Annotated[
        str | None,
        Field(
            default=None,
            description="Start threshold type used by `color_scale` and `data_bar` rules.",
        ),
    ]
    start_value: Annotated[
        ThresholdValue | None,
        Field(
            default=None,
            description="Start threshold value used by `color_scale` and `data_bar` rules.",
        ),
    ]
    start_color: Annotated[
        str | None,
        Field(
            default=None,
            description="Start color hex RGB value used by `color_scale` rules.",
        ),
    ]
    mid_type: Annotated[
        str | None,
        Field(
            default=None,
            description="Middle threshold type used by three-color `color_scale` rules.",
        ),
    ]
    mid_value: Annotated[
        ThresholdValue | None,
        Field(
            default=None,
            description="Middle threshold value used by three-color `color_scale` rules.",
        ),
    ]
    mid_color: Annotated[
        str | None,
        Field(
            default=None,
            description="Middle color hex RGB value used by three-color `color_scale` rules.",
        ),
    ]
    end_type: Annotated[
        str | None,
        Field(
            default=None,
            description="End threshold type used by `color_scale` and `data_bar` rules.",
        ),
    ]
    end_value: Annotated[
        ThresholdValue | None,
        Field(
            default=None,
            description="End threshold value used by `color_scale` and `data_bar` rules.",
        ),
    ]
    end_color: Annotated[
        str | None,
        Field(
            default=None,
            description="End color hex RGB value used by `color_scale` rules.",
        ),
    ]
    color: Annotated[
        str | None,
        Field(
            default=None,
            description="Bar color hex RGB value used by `data_bar` rules.",
        ),
    ]
    show_value: Annotated[
        bool | None,
        Field(
            default=None,
            description="Whether cell values remain visible for `data_bar` and `icon_set` rules.",
        ),
    ]
    min_length: Annotated[
        int | None,
        Field(
            default=None,
            description="Minimum data-bar length percentage.",
        ),
    ]
    max_length: Annotated[
        int | None,
        Field(
            default=None,
            description="Maximum data-bar length percentage.",
        ),
    ]
    icon_style: Annotated[
        str | None,
        Field(
            default=None,
            description="Excel icon-set style such as `3TrafficLights1`.",
        ),
    ]
    value_type: Annotated[
        str | None,
        Field(
            default=None,
            description="Threshold type used by `icon_set` rules.",
        ),
    ]
    values: Annotated[
        list[ThresholdValue] | None,
        Field(
            default=None,
            description="Threshold values used by `icon_set` rules.",
        ),
    ]
    percent: Annotated[
        bool | None,
        Field(
            default=None,
            description="Whether `icon_set` thresholds are percentages.",
        ),
    ]
    reverse: Annotated[
        bool | None,
        Field(
            default=None,
            description="Whether `icon_set` icon order is reversed.",
        ),
    ]


def _normalize_workbook_path(filepath: str | Path) -> str:
    return str(Path(filepath).expanduser().resolve(strict=False))


def _normalize_allowed_workbook_paths(
    workbook_paths: Sequence[str | Path],
) -> tuple[str, ...]:
    normalized_paths: list[str] = []
    seen_paths: set[str] = set()

    for workbook_path in workbook_paths:
        resolved_path = _normalize_workbook_path(workbook_path)
        if resolved_path in seen_paths:
            continue
        normalized_paths.append(resolved_path)
        seen_paths.add(resolved_path)

    return tuple(normalized_paths)


def configure_allowed_workbooks(workbook_paths: Sequence[str | Path]) -> None:
    """Configure default workbook file paths the Excel tools may access."""

    global ALLOWED_WORKBOOK_PATHS

    ALLOWED_WORKBOOK_PATHS = _normalize_allowed_workbook_paths(workbook_paths)


def push_allowed_workbooks(
    workbook_paths: Sequence[str | Path],
) -> Token[tuple[str, ...]]:
    """Temporarily scope workbook access for the current tool invocation."""

    normalized_paths = _normalize_allowed_workbook_paths(workbook_paths)
    return SCOPED_ALLOWED_WORKBOOK_PATHS.set(normalized_paths)


def pop_allowed_workbooks(token: Token[tuple[str, ...]]) -> None:
    """Restore the prior scoped workbook access after a tool invocation."""

    SCOPED_ALLOWED_WORKBOOK_PATHS.reset(token)


def scope_tools_to_workbooks(
    tools: Sequence[Any],
    workbook_paths: Sequence[str | Path],
) -> list[Any]:
    """Clone tool definitions so each invocation uses its own workbook scope."""

    scoped_tools: list[Any] = []

    for tool in tools:
        original_invoker = tool.on_invoke_tool

        async def scoped_invoker(
            ctx: Any,
            input: str,
            *,
            _workbook_paths: Sequence[str | Path] = workbook_paths,
            _original_invoker: Any = original_invoker,
        ) -> Any:
            token = push_allowed_workbooks(_workbook_paths)
            try:
                return await _original_invoker(ctx, input)
            finally:
                pop_allowed_workbooks(token)

        scoped_tools.append(replace(tool, on_invoke_tool=scoped_invoker))

    return scoped_tools


def _get_excel_path(filename: str) -> str:
    workbook_reference = filename.strip()
    if not workbook_reference:
        raise ValueError("Workbook filepath is required")

    allowed_workbook_paths = (
        SCOPED_ALLOWED_WORKBOOK_PATHS.get() or ALLOWED_WORKBOOK_PATHS
    )

    if not allowed_workbook_paths:
        raise ValueError(
            "No workbook files are configured. Provide allowed workbook paths before using Excel tools."
        )

    candidate_path = Path(workbook_reference).expanduser()
    if not candidate_path.is_absolute():
        raise ValueError(
            "Workbook access denied: use an absolute configured workbook path."
        )

    resolved_path = _normalize_workbook_path(candidate_path)
    if resolved_path in allowed_workbook_paths:
        return resolved_path

    allowed_paths = ", ".join(allowed_workbook_paths)
    raise ValueError(
        f"Workbook access denied: {workbook_reference}."
        " Use one of the configured workbook paths."
        f" Allowed workbook paths: {allowed_paths}"
    )


def _protection_to_dict(
    protection: FormatProtectionOptions | None,
) -> dict[str, bool] | None:
    if protection is None:
        return None

    protection_data = protection.model_dump(exclude_none=True)
    return protection_data or None


def _conditional_format_to_dict(
    conditional_format: ConditionalFormatOptions | None,
) -> dict[str, object] | None:
    if conditional_format is None:
        return None

    rule_type = conditional_format.type
    params: dict[str, object] = {}

    if rule_type in {"cell_is", "formula"}:
        if conditional_format.formula is not None:
            params["formula"] = conditional_format.formula
        if conditional_format.stop_if_true is not None:
            params["stopIfTrue"] = conditional_format.stop_if_true
        if rule_type == "cell_is" and conditional_format.operator is not None:
            params["operator"] = conditional_format.operator
        if conditional_format.fill is not None:
            params["fill"] = {"fgColor": conditional_format.fill.fg_color}

    elif rule_type == "color_scale":
        for key in (
            "start_type",
            "start_value",
            "start_color",
            "mid_type",
            "mid_value",
            "mid_color",
            "end_type",
            "end_value",
            "end_color",
        ):
            value = getattr(conditional_format, key)
            if value is None:
                continue
            params[key] = value

    elif rule_type == "data_bar":
        key_mapping = {
            "start_type": conditional_format.start_type,
            "start_value": conditional_format.start_value,
            "end_type": conditional_format.end_type,
            "end_value": conditional_format.end_value,
            "color": conditional_format.color,
            "showValue": conditional_format.show_value,
            "minLength": conditional_format.min_length,
            "maxLength": conditional_format.max_length,
        }
        for key, value in key_mapping.items():
            if value is None:
                continue
            params[key] = value

    elif rule_type == "icon_set":
        key_mapping = {
            "icon_style": conditional_format.icon_style,
            "type": conditional_format.value_type,
            "values": conditional_format.values,
            "showValue": conditional_format.show_value,
            "percent": conditional_format.percent,
            "reverse": conditional_format.reverse,
        }
        for key, value in key_mapping.items():
            if value is None:
                continue
            params[key] = value

    return {"type": rule_type, "params": params}


@function_tool
def apply_formula(filepath: str, sheet_name: str, cell: str, formula: str) -> str:
    """Apply an Excel formula to a cell.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the target worksheet.
        cell (str): Target cell reference.
        formula (str): Excel formula to validate and write.

    Returns:
        str: Success message or an `Error: ...` string for handled validation failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        validation = validate_formula_impl(full_path, sheet_name, cell, formula)
        if validation is None:
            return "Error: Formula validation returned no result"
        if isinstance(validation, dict) and "error" in validation:
            return f"Error: {validation['error']}"

        result = apply_formula_impl(full_path, sheet_name, cell, formula)
        return result["message"]
    except (ValidationError, CalculationError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error applying formula: {e}")
        raise


@function_tool
def validate_formula_syntax(
    filepath: str,
    sheet_name: str,
    cell: str,
    formula: str,
) -> str:
    """Validate Excel formula syntax without applying it.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the target worksheet.
        cell (str): Cell reference used for context during validation.
        formula (str): Excel formula to validate.

    Returns:
        str: Validation message or an `Error: ...` string for handled failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = validate_formula_impl(full_path, sheet_name, cell, formula)
        if result is None:
            return "Error: Formula validation returned no result"
        return result["message"]
    except (ValidationError, CalculationError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error validating formula: {e}")
        raise


@function_tool
def format_range(
    filepath: str,
    sheet_name: str,
    start_cell: str,
    end_cell: str | None = None,
    bold: bool = False,
    italic: bool = False,
    underline: bool = False,
    font_size: int | None = None,
    font_color: str | None = None,
    bg_color: str | None = None,
    border_style: str | None = None,
    border_color: str | None = None,
    number_format: str | None = None,
    alignment: str | None = None,
    wrap_text: bool = False,
    merge_cells: bool = False,
    protection: FormatProtectionOptions | None = None,
    conditional_format: ConditionalFormatOptions | None = None,
) -> str:
    """Apply formatting to a range of cells.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the target worksheet.
        start_cell (str): Starting cell of the target range.
        end_cell (str | None): Optional ending cell of the target range.
        bold (bool): Whether to make text bold.
        italic (bool): Whether to make text italic.
        underline (bool): Whether to underline text.
        font_size (int | None): Optional font size.
        font_color (str | None): Optional font color hex value.
        bg_color (str | None): Optional background color hex value.
        border_style (str | None): Optional border style.
        border_color (str | None): Optional border color hex value.
        number_format (str | None): Optional Excel number format string.
        alignment (str | None): Optional horizontal alignment.
        wrap_text (bool): Whether to wrap text.
        merge_cells (bool): Whether to merge the selected range.
        protection (FormatProtectionOptions | None): Optional protection settings.
        conditional_format (ConditionalFormatOptions | None): Optional conditional formatting definition.

    Returns:
        str: Success message or an `Error: ...` string for handled formatting failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        format_range_impl(
            filepath=full_path,
            sheet_name=sheet_name,
            start_cell=start_cell,
            end_cell=end_cell,
            bold=bold,
            italic=italic,
            underline=underline,
            font_size=font_size,
            font_color=font_color,
            bg_color=bg_color,
            border_style=border_style,
            border_color=border_color,
            number_format=number_format,
            alignment=alignment,
            wrap_text=wrap_text,
            merge_cells=merge_cells,
            protection=_protection_to_dict(protection),
            conditional_format=_conditional_format_to_dict(conditional_format),
        )
        return "Range formatted successfully"
    except (ValidationError, FormattingError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error formatting range: {e}")
        raise


@function_tool
def read_data_from_excel(
    filepath: str,
    sheet_name: str,
    start_cell: str = "A1",
    end_cell: str | None = None,
    preview_only: bool = False,
) -> str:
    """Read data from an Excel worksheet with validation metadata.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the source worksheet.
        start_cell (str): Starting cell reference.
        end_cell (str | None): Optional ending cell reference.
        preview_only (bool): Reserved compatibility flag. The current implementation ignores this value.

    Returns:
        str: JSON string with structured cell data, or a plain message when no data is found.
    """
    _ = preview_only

    try:
        full_path = _get_excel_path(filepath)
        result = read_excel_range_with_metadata(
            full_path, sheet_name, start_cell, end_cell
        )
        if not result or not result.get("cells"):
            return "No data found in specified range"

        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        logger.error(f"Error reading data: {e}")
        raise


@function_tool
def write_data_to_excel(
    filepath: str,
    sheet_name: str,
    data: list[list[CellValue]],
    start_cell: str = "A1",
) -> str:
    """Write row-based data to an Excel worksheet.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the target worksheet.
        data (list[list[str | int | float | bool]]): List of rows to write. Use empty strings for blank-looking cells.
        start_cell (str): Starting cell where the write begins.

    Returns:
        str: Success message or an `Error: ...` string for handled write failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = write_data(full_path, sheet_name, data, start_cell)
        return result["message"]
    except (ValidationError, DataError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error writing data: {e}")
        raise


@function_tool
def create_workbook(filepath: str) -> str:
    """Create a new Excel workbook.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist for the workbook to create.

    Returns:
        str: Success message or an `Error: ...` string for handled workbook failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        create_workbook_impl(full_path)
        return f"Created workbook at {full_path}"
    except WorkbookError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error creating workbook: {e}")
        raise


@function_tool
def create_worksheet(filepath: str, sheet_name: str) -> str:
    """Create a new worksheet in an existing workbook.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the worksheet to create.

    Returns:
        str: Success message or an `Error: ...` string for handled worksheet failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = create_worksheet_impl(full_path, sheet_name)
        return result["message"]
    except (ValidationError, WorkbookError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error creating worksheet: {e}")
        raise


@function_tool
def create_chart(
    filepath: str,
    sheet_name: str,
    data_range: str,
    chart_type: str,
    target_cell: str,
    title: str = "",
    x_axis: str = "",
    y_axis: str = "",
) -> str:
    """Create a chart in a worksheet.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the target worksheet.
        data_range (str): Source range for chart data.
        chart_type (str): Chart type to create.
        target_cell (str): Cell where the chart should be placed.
        title (str): Optional chart title.
        x_axis (str): Optional X-axis label.
        y_axis (str): Optional Y-axis label.

    Returns:
        str: Success message or an `Error: ...` string for handled chart failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = create_chart_impl(
            filepath=full_path,
            sheet_name=sheet_name,
            data_range=data_range,
            chart_type=chart_type,
            target_cell=target_cell,
            title=title,
            x_axis=x_axis,
            y_axis=y_axis,
        )
        return result["message"]
    except (ValidationError, ChartError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error creating chart: {e}")
        raise


@function_tool
def create_pivot_table(
    filepath: str,
    sheet_name: str,
    data_range: str,
    rows: list[str],
    values: list[str],
    columns: list[str] | None = None,
    agg_func: str = "mean",
) -> str:
    """Create a pivot-style summary table in a worksheet.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the source worksheet.
        data_range (str): Source data range.
        rows (list[str]): Field names to use as row labels.
        values (list[str]): Field names to aggregate.
        columns (list[str] | None): Optional field names for column labels.
        agg_func (str): Aggregation function name.

    Returns:
        str: Success message or an `Error: ...` string for handled pivot failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = create_pivot_table_impl(
            filepath=full_path,
            sheet_name=sheet_name,
            data_range=data_range,
            rows=rows,
            values=values,
            columns=columns or [],
            agg_func=agg_func,
        )
        return result["message"]
    except (ValidationError, PivotError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error creating pivot table: {e}")
        raise


@function_tool
def create_table(
    filepath: str,
    sheet_name: str,
    data_range: str,
    table_name: str | None = None,
    table_style: str = "TableStyleMedium9",
) -> str:
    """Create a native Excel table from a range of data.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the target worksheet.
        data_range (str): Cell range to convert into a table.
        table_name (str | None): Optional table name.
        table_style (str): Excel table style name.

    Returns:
        str: Success message or an `Error: ...` string for handled table failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = create_table_impl(
            filepath=full_path,
            sheet_name=sheet_name,
            data_range=data_range,
            table_name=table_name,
            table_style=table_style,
        )
        return result["message"]
    except DataError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error creating table: {e}")
        raise


@function_tool
def copy_worksheet(filepath: str, source_sheet: str, target_sheet: str) -> str:
    """Copy a worksheet within a workbook.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        source_sheet (str): Name of the worksheet to copy.
        target_sheet (str): Name of the new worksheet.

    Returns:
        str: Success message or an `Error: ...` string for handled sheet failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = copy_sheet(full_path, source_sheet, target_sheet)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error copying worksheet: {e}")
        raise


@function_tool
def delete_worksheet(filepath: str, sheet_name: str) -> str:
    """Delete a worksheet from a workbook.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the worksheet to delete.

    Returns:
        str: Success message or an `Error: ...` string for handled sheet failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = delete_sheet(full_path, sheet_name)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error deleting worksheet: {e}")
        raise


@function_tool
def rename_worksheet(filepath: str, old_name: str, new_name: str) -> str:
    """Rename a worksheet in a workbook.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        old_name (str): Current worksheet name.
        new_name (str): New worksheet name.

    Returns:
        str: Success message or an `Error: ...` string for handled sheet failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = rename_sheet(full_path, old_name, new_name)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error renaming worksheet: {e}")
        raise


@function_tool
def get_workbook_metadata(filepath: str, include_ranges: bool = False) -> str:
    """Get workbook metadata including sheets and optionally used ranges.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        include_ranges (bool): Whether to include used range data.

    Returns:
        str: Stringified workbook metadata or an `Error: ...` string for handled failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = get_workbook_info(full_path, include_ranges=include_ranges)
        return str(result)
    except WorkbookError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error getting workbook metadata: {e}")
        raise


@function_tool
def merge_cells(filepath: str, sheet_name: str, start_cell: str, end_cell: str) -> str:
    """Merge a range of cells.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the target worksheet.
        start_cell (str): Starting cell of the range.
        end_cell (str): Ending cell of the range.

    Returns:
        str: Success message or an `Error: ...` string for handled merge failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = merge_range(full_path, sheet_name, start_cell, end_cell)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error merging cells: {e}")
        raise


@function_tool
def unmerge_cells(
    filepath: str, sheet_name: str, start_cell: str, end_cell: str
) -> str:
    """Unmerge a previously merged range of cells.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the target worksheet.
        start_cell (str): Starting cell of the range.
        end_cell (str): Ending cell of the range.

    Returns:
        str: Success message or an `Error: ...` string for handled unmerge failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = unmerge_range(full_path, sheet_name, start_cell, end_cell)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error unmerging cells: {e}")
        raise


@function_tool
def get_merged_cells(filepath: str, sheet_name: str) -> str:
    """Get merged cell ranges in a worksheet.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the target worksheet.

    Returns:
        str: Stringified list of merged ranges or an `Error: ...` string for handled failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        return str(get_merged_ranges(full_path, sheet_name))
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error getting merged cells: {e}")
        raise


@function_tool
def copy_range(
    filepath: str,
    sheet_name: str,
    source_start: str,
    source_end: str,
    target_start: str,
    target_sheet: str | None = None,
) -> str:
    """Copy a range of cells to another location.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the source worksheet.
        source_start (str): Starting cell of the source range.
        source_end (str): Ending cell of the source range.
        target_start (str): Starting cell for the copied data.
        target_sheet (str | None): Optional destination worksheet name.

    Returns:
        str: Success message or an `Error: ...` string for handled copy failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = copy_range_operation(
            full_path,
            sheet_name,
            source_start,
            source_end,
            target_start,
            target_sheet or sheet_name,
        )
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error copying range: {e}")
        raise


@function_tool
def delete_range(
    filepath: str,
    sheet_name: str,
    start_cell: str,
    end_cell: str,
    shift_direction: str = "up",
) -> str:
    """Delete a range of cells and shift the remaining cells.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the target worksheet.
        start_cell (str): Starting cell of the range.
        end_cell (str): Ending cell of the range.
        shift_direction (str): Direction to shift remaining cells.

    Returns:
        str: Success message or an `Error: ...` string for handled delete failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = delete_range_operation(
            full_path,
            sheet_name,
            start_cell,
            end_cell,
            shift_direction,
        )
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error deleting range: {e}")
        raise


@function_tool
def validate_excel_range(
    filepath: str,
    sheet_name: str,
    start_cell: str,
    end_cell: str | None = None,
) -> str:
    """Validate whether an Excel range exists and is well formed.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the target worksheet.
        start_cell (str): Starting cell of the range.
        end_cell (str | None): Optional ending cell of the range.

    Returns:
        str: Validation message or an `Error: ...` string for handled failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        range_str = start_cell if not end_cell else f"{start_cell}:{end_cell}"
        result = validate_range_impl(full_path, sheet_name, range_str)
        return result["message"]
    except ValidationError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error validating range: {e}")
        raise


@function_tool
def get_data_validation_info(filepath: str, sheet_name: str) -> str:
    """Get all data validation rules for a worksheet.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the target worksheet.

    Returns:
        str: JSON string with validation metadata, or a plain message when none exists.
    """
    try:
        full_path = _get_excel_path(filepath)

        wb = load_workbook(full_path, read_only=False)
        if sheet_name not in wb.sheetnames:
            return f"Error: Sheet '{sheet_name}' not found"

        ws = wb[sheet_name]
        validations = get_all_validation_ranges(ws)
        wb.close()

        if not validations:
            return "No data validation rules found in this worksheet"

        return json.dumps(
            {"sheet_name": sheet_name, "validation_rules": validations},
            indent=2,
            default=str,
        )

    except Exception as e:
        logger.error(f"Error getting validation info: {e}")
        raise


@function_tool
def insert_rows(filepath: str, sheet_name: str, start_row: int, count: int = 1) -> str:
    """Insert one or more rows at the specified position.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the target worksheet.
        start_row (int): First row number where insertion begins.
        count (int): Number of rows to insert.

    Returns:
        str: Success message or an `Error: ...` string for handled row insertion failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = insert_row(full_path, sheet_name, start_row, count)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error inserting rows: {e}")
        raise


@function_tool
def insert_columns(
    filepath: str, sheet_name: str, start_col: int, count: int = 1
) -> str:
    """Insert one or more columns at the specified position.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the target worksheet.
        start_col (int): First column number where insertion begins.
        count (int): Number of columns to insert.

    Returns:
        str: Success message or an `Error: ...` string for handled column insertion failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = insert_cols(full_path, sheet_name, start_col, count)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error inserting columns: {e}")
        raise


@function_tool
def delete_sheet_rows(
    filepath: str,
    sheet_name: str,
    start_row: int,
    count: int = 1,
) -> str:
    """Delete one or more worksheet rows.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the target worksheet.
        start_row (int): First row number to delete.
        count (int): Number of rows to delete.

    Returns:
        str: Success message or an `Error: ...` string for handled row deletion failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = delete_rows(full_path, sheet_name, start_row, count)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error deleting rows: {e}")
        raise


@function_tool
def delete_sheet_columns(
    filepath: str,
    sheet_name: str,
    start_col: int,
    count: int = 1,
) -> str:
    """Delete one or more worksheet columns.

    Args:
        filepath (str): Absolute path from the configured workbook allowlist.
        sheet_name (str): Name of the target worksheet.
        start_col (int): First column number to delete.
        count (int): Number of columns to delete.

    Returns:
        str: Success message or an `Error: ...` string for handled column deletion failures.
    """
    try:
        full_path = _get_excel_path(filepath)
        result = delete_cols(full_path, sheet_name, start_col, count)
        return result["message"]
    except (ValidationError, SheetError) as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error deleting columns: {e}")
        raise
