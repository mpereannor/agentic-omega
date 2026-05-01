import logging
from typing import Any

from openpyxl.utils.cell import column_index_from_string, coordinate_from_string
from openpyxl.worksheet.worksheet import Worksheet

logger = logging.getLogger(__name__)


def get_data_validation_for_cell(
    worksheet: Worksheet,
    cell_address: str,
) -> dict[str, Any] | None:
    """Get data validation metadata for a specific cell."""
    try:
        col_letter, row = coordinate_from_string(cell_address)
        col_idx = column_index_from_string(col_letter)

        for dv in worksheet.data_validations.dataValidation:
            if _cell_in_validation_range(row, col_idx, dv):
                return _extract_validation_metadata(dv, cell_address, worksheet)

        return None

    except Exception as e:
        logger.warning(f"Failed to get validation for cell {cell_address}: {e}")
        return None


def _cell_in_validation_range(row: int, col: int, data_validation) -> bool:
    try:
        for cell_range in data_validation.sqref.ranges:
            if (
                cell_range.min_row <= row <= cell_range.max_row
                and cell_range.min_col <= col <= cell_range.max_col
            ):
                return True
        return False
    except Exception as e:
        logger.warning(
            "Error checking if cell (%s, %s) is in validation range for DV sqref '%s': %s",
            row,
            col,
            getattr(data_validation, "sqref", "N/A"),
            e,
        )
        return False


def _extract_validation_metadata(
    data_validation,
    cell_address: str,
    worksheet: Worksheet | None = None,
) -> dict[str, Any]:
    try:
        validation_info = {
            "cell": cell_address,
            "has_validation": True,
            "validation_type": data_validation.type,
            "allow_blank": data_validation.allowBlank,
        }

        if data_validation.operator:
            validation_info["operator"] = data_validation.operator

        if data_validation.prompt:
            validation_info["prompt"] = data_validation.prompt
        if data_validation.promptTitle:
            validation_info["prompt_title"] = data_validation.promptTitle
        if data_validation.error:
            validation_info["error_message"] = data_validation.error
        if data_validation.errorTitle:
            validation_info["error_title"] = data_validation.errorTitle

        if data_validation.type == "list" and data_validation.formula1:
            allowed_values = _extract_list_values(data_validation.formula1, worksheet)
            validation_info["allowed_values"] = allowed_values
        elif data_validation.formula1:
            validation_info["formula1"] = data_validation.formula1
            if data_validation.formula2:
                validation_info["formula2"] = data_validation.formula2

        return validation_info

    except Exception as e:
        logger.warning(f"Failed to extract validation metadata: {e}")
        return {
            "cell": cell_address,
            "has_validation": True,
            "validation_type": "unknown",
            "error": f"Failed to parse validation: {e}",
        }


def _extract_list_values(formula: str, worksheet: Worksheet | None = None) -> list[str]:
    try:
        formula = formula.strip('"')

        if "," in formula:
            values = [value.strip().strip('"') for value in formula.split(",")]
            return [value for value in values if value]

        if (":" in formula or formula.startswith("$")) and worksheet:
            try:
                range_ref = formula
                if formula.startswith("="):
                    range_ref = formula[1:]

                actual_values: list[str] = []
                range_cells = worksheet[range_ref]

                if hasattr(range_cells, "value"):
                    if range_cells.value is not None:
                        actual_values.append(str(range_cells.value))
                else:
                    for row_of_cells in range_cells:
                        if hasattr(row_of_cells, "value"):
                            if row_of_cells.value is not None:
                                actual_values.append(str(row_of_cells.value))
                        else:
                            for cell in row_of_cells:
                                if cell.value is not None:
                                    actual_values.append(str(cell.value))

                if actual_values:
                    return actual_values
                return [f"Range: {formula} (empty or unresolvable)"]

            except Exception as e:
                logger.warning(
                    f"Could not resolve range '{formula}' for list validation: {e}"
                )
                return [f"Range: {formula} (resolution error)"]

        if ":" in formula or formula.startswith("$"):
            return [f"Range: {formula}"]

        return [formula.strip('"')]

    except Exception as e:
        logger.warning(f"Failed to parse list formula '{formula}': {e}")
        return [formula]


def get_all_validation_ranges(worksheet: Worksheet) -> list[dict[str, Any]]:
    """Get all data validation ranges in a worksheet."""
    validations: list[dict[str, Any]] = []

    try:
        for dv in worksheet.data_validations.dataValidation:
            validation_info = {
                "ranges": str(dv.sqref),
                "validation_type": dv.type,
                "allow_blank": dv.allowBlank,
            }

            if dv.type == "list" and dv.formula1:
                validation_info["allowed_values"] = _extract_list_values(
                    dv.formula1,
                    worksheet,
                )

            validations.append(validation_info)

    except Exception as e:
        logger.warning(f"Failed to get validation ranges: {e}")

    return validations
