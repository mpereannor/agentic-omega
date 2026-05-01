from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Any, Annotated, Iterable

from agents import Agent, ModelSettings
from pydantic import BaseModel, Field

from tools.excels import (
    apply_formula,
    copy_range,
    copy_worksheet,
    create_chart,
    create_pivot_table,
    create_table,
    create_workbook,
    create_worksheet,
    delete_range,
    delete_sheet_columns,
    delete_sheet_rows,
    delete_worksheet,
    format_range,
    get_data_validation_info,
    get_merged_cells,
    get_workbook_metadata,
    insert_columns,
    insert_rows,
    merge_cells,
    read_data_from_excel,
    rename_worksheet,
    unmerge_cells,
    validate_excel_range,
    validate_formula_syntax,
    write_data_to_excel,
)
from tools.excels import tools as excel_tools_module

ROOT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_WORKBOOK_DIR = ROOT_DIR / "data" / "runtime" / "excels"
READ_ONLY_EXCEL_TOOLS = (
    "get_workbook_metadata",
    "read_data_from_excel",
    "get_merged_cells",
    "validate_formula_syntax",
    "validate_excel_range",
    "get_data_validation_info",
)
MINIMAL_EDIT_EXCEL_TOOLS = (
    "insert_rows",
    "write_data_to_excel",
    "delete_sheet_rows",
)
DEFAULT_EXCEL_AGENT_TOOLS = (*READ_ONLY_EXCEL_TOOLS, *MINIMAL_EDIT_EXCEL_TOOLS)
ALL_EXCEL_TOOLS = (
    apply_formula,
    copy_range,
    copy_worksheet,
    create_chart,
    create_pivot_table,
    create_table,
    create_workbook,
    create_worksheet,
    delete_range,
    delete_sheet_columns,
    delete_sheet_rows,
    delete_worksheet,
    format_range,
    get_data_validation_info,
    get_merged_cells,
    get_workbook_metadata,
    insert_columns,
    insert_rows,
    merge_cells,
    read_data_from_excel,
    rename_worksheet,
    unmerge_cells,
    validate_excel_range,
    validate_formula_syntax,
    write_data_to_excel,
)
EXCEL_TOOL_REGISTRY = {tool.name: tool for tool in ALL_EXCEL_TOOLS}


class ExcelAgentOutput(BaseModel):
    """Structured response returned by the Excel agent."""

    summary: Annotated[
        str | None,
        Field(
            default=None,
            description="Short narrative of the spreadsheet work completed or findings returned.",
        ),
    ]
    workbooks: Annotated[
        list[str],
        Field(
            default_factory=list,
            description="Absolute workbook paths that were inspected or modified.",
        ),
    ]
    findings: Annotated[
        list[str],
        Field(
            default_factory=list,
            description="Important workbook facts, calculations, or validations discovered.",
        ),
    ]
    changes: Annotated[
        list[str],
        Field(
            default_factory=list,
            description="Concrete spreadsheet updates that were applied, including workbook, sheet, or range when possible.",
        ),
    ]
    gaps: Annotated[
        list[str],
        Field(
            default_factory=list,
            description="Missing files, blocked actions, or follow-up items that prevented full completion.",
        ),
    ]


def _resolve_excel_tools(allowed_tools: tuple[str, ...]) -> list[Any]:
    unknown_tools = [
        tool_name for tool_name in allowed_tools if tool_name not in EXCEL_TOOL_REGISTRY
    ]
    if unknown_tools:
        unknown_display = ", ".join(sorted(unknown_tools))
        raise ValueError(f"Unknown Excel tool name(s): {unknown_display}")

    return [EXCEL_TOOL_REGISTRY[tool_name] for tool_name in allowed_tools]


def _get_default_workbook_paths() -> Iterable[Path]:
    return sorted(DEFAULT_WORKBOOK_DIR.glob("*.xlsx"))


def _resolve_allowed_workbook_paths(
    workbook_paths: Sequence[str | Path] | None,
) -> list[Path]:
    if workbook_paths is None:
        candidate_paths: Iterable[str | Path] = _get_default_workbook_paths()
    else:
        if isinstance(workbook_paths, (str, Path)):
            raise ValueError(
                "workbook_paths must be a list or tuple of workbook file paths"
            )
        candidate_paths = workbook_paths

    resolved_paths: list[Path] = []
    seen_paths: set[Path] = set()
    missing_paths: list[str] = []

    for workbook_path in candidate_paths:
        resolved_path = Path(workbook_path).expanduser().resolve()
        if not resolved_path.is_file():
            missing_paths.append(str(resolved_path))
            continue

        if resolved_path in seen_paths:
            continue

        resolved_paths.append(resolved_path)
        seen_paths.add(resolved_path)

    if missing_paths:
        missing_display = ", ".join(sorted(missing_paths))
        raise ValueError(f"Excel workbook file(s) not found: {missing_display}")

    return resolved_paths


def create_excel_agent(
    workbook_paths: Sequence[str | Path] | None = None,
    tools: tuple[str, ...] = DEFAULT_EXCEL_AGENT_TOOLS,
    additional_instructions: str = "",
    model: str = "gpt-5.4",
    name: str = "Excel Agent",
) -> Agent:
    """Create an Excel specialist agent backed by local function tools."""

    resolved_workbook_paths = _resolve_allowed_workbook_paths(workbook_paths)
    enabled_tools = excel_tools_module.scope_tools_to_workbooks(
        _resolve_excel_tools(tools),
        resolved_workbook_paths,
    )
    workbook_listing = "\n".join(f"- {path}" for path in resolved_workbook_paths)
    workbook_listing_clause = (
        f"These workbook files are currently available:\n{workbook_listing}"
        if workbook_listing
        else "No workbook files are currently configured for this agent."
    )
    enabled_tool_names = ", ".join(tools)
    is_read_only = all(tool_name in READ_ONLY_EXCEL_TOOLS for tool_name in tools)
    mode_clause = (
        "You are in read-only mode. Do not modify workbooks. If the user asks for edits, explain that editing is disabled and record that in `gaps`."
        if is_read_only
        else "You have limited edit access. Only make explicit user-requested changes, and only by inserting rows or updating existing cells with `write_data_to_excel`."
    )
    instructions = f"""
You are BCI's Excel specialist.
Use the provided Excel function tools to inspect local workbooks and perform a very small set of spreadsheet edits when enabled.
Only work with the exact workbook paths in the configured allowlist.
Use absolute workbook paths for every tool call.
Enabled Excel tools: {enabled_tool_names}
{workbook_listing_clause}
{mode_clause}
Inspect workbook metadata and the relevant sheet or range before answering.
Never invent workbook contents, formulas, worksheets, or cell values.
If the user asks for a workbook outside the configured workbook allowlist, refuse and record that in `gaps`.
When updating an existing row, first read the current row data, then write only the intended replacement values back to that row.
Keep edits minimal and targeted. Do not perform broader workbook restructuring unless the user explicitly asks and the required tool is enabled.
Put important workbook facts and calculations in `findings`.
Describe every modification in `changes`, including workbook path, sheet name, and row or cell range when possible.
Return a response that matches the structured output schema.
""".strip()
    additional_instructions = additional_instructions.strip()
    if additional_instructions:
        instructions = (
            f"{instructions}\nAdditional instructions:\n{additional_instructions}"
        )

    return Agent(
        name=name,
        instructions=instructions,
        model=model,
        model_settings=ModelSettings(tool_choice="auto"),
        tools=enabled_tools,
        output_type=ExcelAgentOutput,
        input_guardrails=[],
        output_guardrails=[],
    )


def create_read_only_excel_agent(
    additional_instructions: str = "",
    model: str = "gpt-5.4",
    workbook_paths: Sequence[str | Path] | None = None,
    name: str = "Excel Agent",
) -> Agent:
    """Create a read-only Excel agent."""

    return create_excel_agent(
        workbook_paths=workbook_paths,
        tools=READ_ONLY_EXCEL_TOOLS,
        additional_instructions=additional_instructions,
        model=model,
        name=name,
    )


def create_write_excel_agent(
    additional_instructions: str = "",
    model: str = "gpt-5.4",
    workbook_paths: Sequence[str | Path] | None = None,
    name: str = "Excel Agent",
) -> Agent:
    """Create an Excel agent with write access."""

    return create_excel_agent(
        workbook_paths=workbook_paths,
        tools=DEFAULT_EXCEL_AGENT_TOOLS,
        additional_instructions=additional_instructions,
        model=model,
        name=name,
    )


MAX_TURNS_PAYROLL_DATES = 15
MAX_TURNS_PROVISIONING_MATRIX = 15
MAX_TURNS_RELOCATION_TRACKER = 15
MAX_TURNS_INTERVIEW_TRAINING = 15

PAYROLL_START_DATES_WORKBOOK = (
    DEFAULT_WORKBOOK_DIR / "Payroll_BiWeekly_Start Dates 2026.xlsx"
)
PROVISIONING_MATRIX_WORKBOOK = (
    DEFAULT_WORKBOOK_DIR / "Persona and Device Provisioning Matrix.xlsx"
)
RELOCATION_TRACKER_WORKBOOK = DEFAULT_WORKBOOK_DIR / "Relocation_Hire.xlsx"
INTERVIEW_TRAINING_WORKBOOK = (
    DEFAULT_WORKBOOK_DIR / "Waitlist - Interview Training at BCI.xlsx"
)

PAYROLL_DATES_TOOL_PROMPT = """
Use this tool only when the manager acknowledgement email needs three next upcoming start date options because no provisional start date is available.

The manager agent will pass a `reference_date` in `YYYY-MM-DD` format when available.
Read the allowlisted payroll workbook and inspect the `Payroll - BiWeekly` sheet.
Use the `Orientation Start Date` column as the canonical start-date option column.
Ignore rows where that date is blank.
Return exactly the next three upcoming orientation start dates on or after the reference date, sorted in ascending order.
Include the worksheet name and the matched row references in your response.
""".strip()

PAYROLL_DATES_AGENT_INSTRUCTIONS = """
Focus only on reading the payroll start dates workbook.
Use the exact allowlisted workbook path and do not inspect any other workbook.
Start with workbook metadata, then inspect the `Payroll - BiWeekly` sheet.
The relevant date column is `Orientation Start Date`.
When asked for upcoming options, return the dates in ascending order and keep the response concise.
Do not invent dates or infer options from any other column when `Orientation Start Date` is present.
""".strip()

PROVISIONING_MATRIX_TOOL_PROMPT = """
Use this tool to inspect the Persona and Device Provisioning Matrix workbook and return the best provisioning recommendation for one employee.

The IT onboarding agent will pass these fields when available:
- `department`
- `cost_center`
- `job_title`
- `first_name`
- `last_name`

Use the workbook as the primary source.
Match in this order whenever possible:
1. Department to worksheet
2. Branch row within that worksheet
3. Cost center prefix or other business-unit cue if department naming is ambiguous
4. Job title within the matching row
5. Fallback to the worksheet's `All` row only when a more specific row is not available

Normalize close variants when matching, such as:
- `Human Resources` -> `HR`
- `Private Equity` -> `PE`
- `Infrastructure & Renewable Resources` -> `IRR`
- `Investment Strategy & Risk` -> `ISR`
- `Corporate Data & Operations` or `CDO` -> `CDO`
- `Capital Markets` or `CM&CI` -> `CM&CI`
- `Investment Operations` -> `IO`

Read workbook metadata and relevant sheet ranges before deciding.
Return the sheet name, matched row details, match basis, applications text, and mobile phone text.
If no confident workbook match exists, say so clearly in `gaps` instead of inventing a row.
""".strip()

PROVISIONING_MATRIX_AGENT_INSTRUCTIONS = """
Focus only on reading the Persona and Device Provisioning Matrix workbook.
Use the exact allowlisted workbook path and do not inspect or reference any other workbook.
Start with workbook metadata so you can identify the correct worksheet.
Prefer a targeted worksheet read instead of broad workbook scans.
When the department name does not exactly match a sheet, normalize obvious abbreviations and prefixes before giving up.
Within a worksheet, inspect the header row and all populated rows needed to determine the best match.
Explain the match basis clearly, such as exact department and exact title, branch fallback, or worksheet baseline fallback.
Return the applications and mobile phone fields exactly as they appear in the workbook when possible.
""".strip()

RELOCATION_TRACKER_TOOL_PROMPT = """
Use this tool only when `relocation_required` is true and the hire needs a row in the relocation tracker workbook.

The offer acceptance agent will pass the relocation payload with these fields when available:
- `candidate_number`
- `requisition_number`
- `first_name`
- `last_name`
- `date_of_hire`
- `base_city`
- `base_province`
- `job_title`
- `department`
- `salary`
- `aip`
- `ltip`
- `relocation_allowance`
- `home`
- `family`
- `job_category`
- `job_level`
- `relocation_required`

Inspect the workbook metadata and existing rows first. Then add or update exactly one relocation row in the allowlisted workbook.
Avoid duplicate tracker rows. The workbook does not expose `candidate_number` or `requisition_number` columns, so use the best workbook-side match available from `first_name`, `last_name`, `date_of_hire`, `job_title`, and `department`, and mention that matching limitation in your response.
If one matching row already exists, update it and report `Updated`. If no matching row exists, insert one new row at the first empty row and report `Created`.
Map the fields into the workbook columns in this order: Last Name, First Name, Date of Hire, City, Prov, Position at Hire, Department, Salary at Hire, AIP, LTIP, Relo, Home (own or rent), Family (y/n), Job Category, Job Level.
Leave missing values blank when needed, and call out pending details in your response.
Return the workbook path, sheet name, row number when known, and whether the relocation tracker result is `Created` or `Updated`.
""".strip()

RELOCATION_TRACKER_AGENT_INSTRUCTIONS = """
Focus on maintaining the relocation hire tracker workbook only.
Use the exact allowlisted workbook path and do not touch any other workbook.
Read workbook metadata and the existing used range before deciding whether to update or insert.
Prefer the `Hire Data` sheet when it exists.
When searching for an existing row, compare the candidate details already present in the workbook instead of inventing new identity columns.
If multiple rows look like possible matches, stop and report the ambiguity in `gaps` instead of guessing.
Keep edits minimal: either update one existing row or insert one new row and populate columns `A:O`.
Do not add worksheets, formulas, comments, or extra columns.
""".strip()

INTERVIEW_TRAINING_TOOL_PROMPT = """
Use this tool only when `is_manager` is true and the employee must be added to the interview training tracking workbook.

The orientation facilitator agent will pass these fields when available:
- `first_name`
- `last_name`
- `start_date`
- `department`
- `job_title`
- `is_manager`

Inspect workbook metadata and the target worksheet before editing.
Use only the allowlisted workbook path.
Prefer the worksheet whose name matches the employee start date in the workbook's style, for example `Mar 17 2026`.
On the matching worksheet, locate the `Name` and `Dept` columns first.
If the employee already exists in the sheet by exact or clear name variant, update the existing row only if the department needs correction and report `Updated`.
If the employee is not present, add exactly one new row at the first empty row under the training list and populate the employee full name and department, leaving other cells blank unless existing sheet conventions clearly require otherwise.
Do not create duplicate rows.
Do not alter historical attendance, registration, notes, or unrelated rows.
Return the workbook path, sheet name, affected row number when known, and whether the interview training document was `Updated` or blocked.
""".strip()

INTERVIEW_TRAINING_AGENT_INSTRUCTIONS = """
Focus on maintaining the interview training waitlist workbook only.
Use the exact allowlisted workbook path and do not touch any other workbook.
Read workbook metadata and the relevant sheet range before editing.
Prefer the worksheet whose name matches the employee start date. For current 2026 sheets, the headers are typically on row 1 with `Name` and `Dept` in the first two columns.
If no exact worksheet matches the start date, inspect available dated worksheets and only choose one when the match is unambiguous. Otherwise record the issue in `gaps`.
When searching for an existing person, compare against exact names and clear close variants already present in the sheet.
Keep edits minimal: update one existing row or insert one new row only.
Do not create worksheets, delete rows, or rewrite unrelated cells.
""".strip()

payroll_dates_agent: Agent = create_read_only_excel_agent(
    name="Payroll Start Dates Excel Agent",
    additional_instructions=PAYROLL_DATES_AGENT_INSTRUCTIONS,
    workbook_paths=[PAYROLL_START_DATES_WORKBOOK],
)
provisioning_matrix_excel_agent: Agent = create_read_only_excel_agent(
    name="Provisioning Matrix Excel Agent",
    additional_instructions=PROVISIONING_MATRIX_AGENT_INSTRUCTIONS,
    workbook_paths=[PROVISIONING_MATRIX_WORKBOOK],
)
relocation_excel_agent: Agent = create_write_excel_agent(
    name="Relocation Tracker Excel Agent",
    additional_instructions=RELOCATION_TRACKER_AGENT_INSTRUCTIONS,
    workbook_paths=[RELOCATION_TRACKER_WORKBOOK],
)
interview_training_excel_agent: Agent = create_write_excel_agent(
    name="Interview Training Excel Agent",
    additional_instructions=INTERVIEW_TRAINING_AGENT_INSTRUCTIONS,
    workbook_paths=[INTERVIEW_TRAINING_WORKBOOK],
)
