"""Document processing tools."""

from typing import Optional


def generate_report(title: str, sections: list[dict]) -> str:
    """Generate a structured markdown report.

    Args:
        title: Report title
        sections: List of dicts with 'heading' and 'content' keys

    Returns:
        Markdown formatted report string
    """
    lines = [f"# {title}\n"]
    for section in sections:
        lines.append(f"## {section.get('heading', '')}")
        lines.append(section.get('content', ''))
        lines.append("")
    return "\n".join(lines)


def format_table(headers: list[str], rows: list[list[str]]) -> str:
    """Format data as a markdown table."""
    if not headers or not rows:
        return ""

    # Create header row
    lines = ["| " + " | ".join(headers) + " |"]
    lines.append("| " + " | ".join("---" for _ in headers) + " |")

    # Create data rows
    for row in rows:
        padded = [str(cell) if i < len(row) else "" for i, cell in enumerate(row)]
        # Ensure row has same number of columns as headers
        while len(padded) < len(headers):
            padded.append("")
        lines.append("| " + " | ".join(padded) + " |")

    return "\n".join(lines)
