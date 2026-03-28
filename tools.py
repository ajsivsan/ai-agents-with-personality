"""
File tools for the dev team agents.
"""

from pathlib import Path
from strands import tool

# Output directory for generated code
OUTPUT_DIR = Path("output")


@tool
def write_file(file_path: str, content: str) -> str:
    """
    Write content to a file. Creates directories if needed.
    
    Args:
        file_path: Path relative to output directory (e.g., "src/api.py")
        content: The file content to write
    
    Returns:
        Confirmation message with the full path
    """
    OUTPUT_DIR.mkdir(exist_ok=True)
    full_path = OUTPUT_DIR / file_path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    
    full_path.write_text(content, encoding="utf-8")
    return f"Written: {full_path}"


@tool
def read_file(file_path: str) -> str:
    """
    Read content from a file in the output directory.
    
    Args:
        file_path: Path relative to output directory
    
    Returns:
        The file content
    """
    full_path = OUTPUT_DIR / file_path
    if not full_path.exists():
        return f"Error: File not found: {full_path}"
    return full_path.read_text(encoding="utf-8")


@tool
def list_files(directory: str = "") -> str:
    """
    List files in the output directory.
    
    Args:
        directory: Subdirectory to list (empty for root)
    
    Returns:
        List of file paths
    """
    target = OUTPUT_DIR / directory if directory else OUTPUT_DIR
    if not target.exists():
        return "No files yet."
    
    files = []
    for path in target.rglob("*"):
        if path.is_file():
            files.append(str(path.relative_to(OUTPUT_DIR)))
    
    return "\n".join(files) if files else "No files yet."
