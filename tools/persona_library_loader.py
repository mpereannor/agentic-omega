from pathlib import Path
from typing import Annotated, Literal

from agents import function_tool
from pydantic import Field

ROOT_DIR = Path(__file__).resolve().parents[1]
PersonaLibraryName = Literal["bci_persona_library"]
PERSONA_LIBRARY_PATHS = {
    "bci_persona_library": (
        ROOT_DIR / "data" / "BCI_Persona_Library_v1.0_prepended.md"
    ),
}


@function_tool
def persona_library_loader_tool(
    document_name: Annotated[
        PersonaLibraryName,
        Field(description="Supported persona library identifier."),
    ],
) -> str:
    """Load a supported persona library document as markdown text.

    Args:
        document_name: Literal identifier for the persona library to load. Use
            `bci_persona_library` for the layered BCI persona guidance used by
            IT onboarding when the provisioning matrix is ambiguous.

    Returns:
        Markdown content for the requested persona library.
    """
    return PERSONA_LIBRARY_PATHS[document_name].read_text(encoding="utf-8").strip()
