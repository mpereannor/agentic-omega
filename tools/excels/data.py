import logging
from pathlib import Path
from typing import Any

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from .cell_utils import parse_cell_range
from .cell_validation import get_data_validation_for_cell
from .exceptions import DataError

logger = logging.getLogger(__name__)


def _validate_write_payload(data: list[list[Any]] | None) -> None:
    if not data:
        raise DataError("No data provided to write")

    for row_index, row in enumerate(data, start=1):
        if row is None:
            raise DataError(f"Row {row_index} is null. Use a list of cell values.")

        for column_index, value in enumerate(row, start=1):
            if value is None:
                column_letter = get_column_letter(column_index)
                raise DataError(
                    "Null cell values are not allowed in write operations because they clear existing cells. "
                    f"Replace {column_letter}{row_index} with an empty string if you want a blank-looking value."
                )


def read_excel_range(
    filepath: Path | str,
    sheet_name: str,
    start_cell: str = "A1",
    end_cell: str | None = None,
    preview_only: bool = False,
) -> list[dict[str, Any]]:
    """Read data from an Excel range with optional preview mode."""
    try:
        wb = load_workbook(filepath, read_only=False)

        if sheet_name not in wb.sheetnames:
            raise DataError(f"Sheet '{sheet_name}' not found")

        ws = wb[sheet_name]

        if ":" in start_cell:
            start_cell, end_cell = start_cell.split(":")

        try:
            start_coords = parse_cell_range(f"{start_cell}:{start_cell}")
            if not start_coords or not all(
                coord is not None for coord in start_coords[:2]
            ):
                raise DataError(f"Invalid start cell reference: {start_cell}")
            start_row, start_col = start_coords[0], start_coords[1]
        except ValueError as e:
            raise DataError(f"Invalid start cell format: {str(e)}")

        if end_cell:
            try:
                end_coords = parse_cell_range(f"{end_cell}:{end_cell}")
                if not end_coords or not all(
                    coord is not None for coord in end_coords[:2]
                ):
                    raise DataError(f"Invalid end cell reference: {end_cell}")
                end_row, end_col = end_coords[0], end_coords[1]
            except ValueError as e:
                raise DataError(f"Invalid end cell format: {str(e)}")
        else:
            if ws.max_row == 1 and ws.max_column == 1 and ws.cell(1, 1).value is None:
                end_row, end_col = start_row, start_col
            else:
                start_row, start_col = ws.min_row, ws.min_column
                end_row, end_col = ws.max_row, ws.max_column

        if start_row > ws.max_row or start_col > ws.max_column:
            logger.warning(
                f"Start cell {start_cell} is outside the sheet's data boundary "
                f"({get_column_letter(ws.min_column)}{ws.min_row}:"
                f"{get_column_letter(ws.max_column)}{ws.max_row}). "
                f"No data will be read."
            )
            return []

        data = []
        for row in range(start_row, end_row + 1):
            row_data = []
            for col in range(start_col, end_col + 1):
                cell = ws.cell(row=row, column=col)
                row_data.append(cell.value)
            if any(value is not None for value in row_data):
                data.append(row_data)

        wb.close()
        return data
    except DataError as e:
        logger.error(str(e))
        raise
    except Exception as e:
        logger.error(f"Failed to read Excel range: {e}")
        raise DataError(str(e))


def write_data(
    filepath: str,
    sheet_name: str | None,
    data: list[list] | None,
    start_cell: str = "A1",
) -> dict[str, str]:
    """Write data to an Excel sheet with workbook handling."""
    try:
        _validate_write_payload(data)

        wb = load_workbook(filepath)

        if not sheet_name:
            active_sheet = wb.active
            if active_sheet is None:
                raise DataError("No active sheet found in workbook")
            sheet_name = active_sheet.title
        elif sheet_name not in wb.sheetnames:
            wb.create_sheet(sheet_name)

        ws = wb[sheet_name]

        try:
            start_coords = parse_cell_range(start_cell)
            if not start_coords or not all(
                coord is not None for coord in start_coords[:2]
            ):
                raise DataError(f"Invalid start cell reference: {start_cell}")
        except ValueError as e:
            raise DataError(f"Invalid start cell format: {str(e)}")

        if len(data) > 0:
            _write_data_to_worksheet(ws, data, start_cell)

        wb.save(filepath)
        wb.close()

        return {"message": f"Data written to {sheet_name}", "active_sheet": sheet_name}
    except DataError as e:
        logger.error(str(e))
        raise
    except Exception as e:
        logger.error(f"Failed to write data: {e}")
        raise DataError(str(e))


def _write_data_to_worksheet(
    worksheet: Worksheet,
    data: list[list],
    start_cell: str = "A1",
) -> None:
    try:
        _validate_write_payload(data)

        try:
            start_coords = parse_cell_range(start_cell)
            if not start_coords or not all(x is not None for x in start_coords[:2]):
                raise DataError(f"Invalid start cell reference: {start_cell}")
            start_row, start_col = start_coords[0], start_coords[1]
        except ValueError as e:
            raise DataError(f"Invalid start cell format: {str(e)}")

        for i, row in enumerate(data):
            for j, value in enumerate(row):
                worksheet.cell(row=start_row + i, column=start_col + j, value=value)
    except DataError as e:
        logger.error(str(e))
        raise
    except Exception as e:
        logger.error(f"Failed to write worksheet data: {e}")
        raise DataError(str(e))


def read_excel_range_with_metadata(
    filepath: Path | str,
    sheet_name: str,
    start_cell: str = "A1",
    end_cell: str | None = None,
    include_validation: bool = True,
) -> dict[str, Any]:
    """Read data from an Excel range with cell metadata and validation rules."""
    try:
        wb = load_workbook(filepath, read_only=False)

        if sheet_name not in wb.sheetnames:
            raise DataError(f"Sheet '{sheet_name}' not found")

        ws = wb[sheet_name]

        if ":" in start_cell:
            start_cell, end_cell = start_cell.split(":")

        try:
            start_coords = parse_cell_range(f"{start_cell}:{start_cell}")
            if not start_coords or not all(
                coord is not None for coord in start_coords[:2]
            ):
                raise DataError(f"Invalid start cell reference: {start_cell}")
            start_row, start_col = start_coords[0], start_coords[1]
        except ValueError as e:
            raise DataError(f"Invalid start cell format: {str(e)}")

        if end_cell:
            try:
                end_coords = parse_cell_range(f"{end_cell}:{end_cell}")
                if not end_coords or not all(
                    coord is not None for coord in end_coords[:2]
                ):
                    raise DataError(f"Invalid end cell reference: {end_cell}")
                end_row, end_col = end_coords[0], end_coords[1]
            except ValueError as e:
                raise DataError(f"Invalid end cell format: {str(e)}")
        else:
            if ws.max_row == 1 and ws.max_column == 1 and ws.cell(1, 1).value is None:
                end_row, end_col = start_row, start_col
            else:
                end_row, end_col = ws.max_row, ws.max_column
                if start_cell == "A1":
                    start_row, start_col = ws.min_row, ws.min_column

        if start_row > ws.max_row or start_col > ws.max_column:
            logger.warning(
                f"Start cell {start_cell} is outside the sheet's data boundary "
                f"({get_column_letter(ws.min_column)}{ws.min_row}:"
                f"{get_column_letter(ws.max_column)}{ws.max_row}). "
                f"No data will be read."
            )
            return {"range": f"{start_cell}:", "sheet_name": sheet_name, "cells": []}

        range_str = (
            f"{get_column_letter(start_col)}{start_row}:"
            f"{get_column_letter(end_col)}{end_row}"
        )
        range_data = {"range": range_str, "sheet_name": sheet_name, "cells": []}

        for row in range(start_row, end_row + 1):
            for col in range(start_col, end_col + 1):
                cell = ws.cell(row=row, column=col)
                cell_address = f"{get_column_letter(col)}{row}"

                cell_data = {
                    "address": cell_address,
                    "value": cell.value,
                    "row": row,
                    "column": col,
                }

                if include_validation:
                    validation_info = get_data_validation_for_cell(ws, cell_address)
                    if validation_info:
                        cell_data["validation"] = validation_info
                    else:
                        cell_data["validation"] = {"has_validation": False}

                range_data["cells"].append(cell_data)

        wb.close()
        return range_data

    except DataError as e:
        logger.error(str(e))
        raise
    except Exception as e:
        logger.error(f"Failed to read Excel range with metadata: {e}")
        raise DataError(str(e))
