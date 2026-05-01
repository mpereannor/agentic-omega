import logging
import uuid

from openpyxl import load_workbook
from openpyxl.worksheet.table import Table, TableStyleInfo

from .exceptions import DataError

logger = logging.getLogger(__name__)


def create_excel_table(
    filepath: str,
    sheet_name: str,
    data_range: str,
    table_name: str | None = None,
    table_style: str = "TableStyleMedium9",
) -> dict:
    """Create a native Excel table for the given data range."""
    try:
        wb = load_workbook(filepath)
        if sheet_name not in wb.sheetnames:
            raise DataError(f"Sheet '{sheet_name}' not found.")

        ws = wb[sheet_name]

        if not table_name:
            table_name = f"Table_{uuid.uuid4().hex[:8]}"

        if table_name in ws.parent.defined_names:
            raise DataError(f"Table name '{table_name}' already exists.")

        table = Table(displayName=table_name, ref=data_range)

        style = TableStyleInfo(
            name=table_style,
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False,
        )
        table.tableStyleInfo = style

        ws.add_table(table)

        wb.save(filepath)

        return {
            "message": f"Successfully created table '{table_name}' in sheet '{sheet_name}'.",
            "table_name": table_name,
            "range": data_range,
        }

    except Exception as e:
        logger.error(f"Failed to create table: {e}")
        raise DataError(str(e))
