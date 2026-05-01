# Excel Tools

This package provides local Excel workbook function tools used by `custom_agents/excel_specialist.py`. The tooling is based on the MCP server from `haris-musa/excel-mcp-server` and was adapted for this repository's Agents SDK workflow.

Original source and inspiration: https://github.com/haris-musa/excel-mcp-server

## Access Model

Excel tools are not intended to access arbitrary files. `excel_specialist.py` creates Excel agents with allowlisted workbook paths, then `scope_tools_to_workbooks()` temporarily scopes each tool invocation to that allowlist.

Rules enforced by `_get_excel_path()`:

- The caller must provide an absolute workbook path.
- The path must match the configured allowlist.
- If no workbooks are configured, Excel access is rejected.

## Tool Groups

Read and inspect:

- `get_workbook_metadata`
- `read_data_from_excel`
- `get_merged_cells`
- `validate_formula_syntax`
- `validate_excel_range`
- `get_data_validation_info`

Limited edits used by workflow Excel agents:

- `insert_rows`
- `write_data_to_excel`
- `delete_sheet_rows`

Additional exported Excel operations:

- `apply_formula`
- `format_range`
- `create_workbook`
- `create_worksheet`
- `create_chart`
- `create_pivot_table`
- `create_table`
- `copy_worksheet`
- `delete_worksheet`
- `rename_worksheet`
- `merge_cells`
- `unmerge_cells`
- `copy_range`
- `delete_range`
- `insert_columns`
- `delete_sheet_columns`

## Workflow Instances

The onboarding workflow does not expose all Excel tools directly to the manager. Instead, it uses scoped Excel agents:

- `payroll_dates_agent`: read-only access to payroll start dates.
- `provisioning_matrix_excel_agent`: read-only access to the provisioning matrix.
- `relocation_excel_agent`: limited-write access to the relocation tracker.
- `interview_training_excel_agent`: limited-write access to the interview training workbook.

See `tools/README.md` and `custom_agents/README.md` for the full workflow wiring.
