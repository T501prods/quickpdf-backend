import pdfplumber
import csv
from io import StringIO
from typing import Tuple
import os
import uuid

def extract_text_from_pdf(path: str) -> str:
    """Extract plain text from all pages of a PDF."""
    chunks = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                chunks.append(page_text)
    return "\n\n".join(chunks)

def extract_tables_from_pdf(path: str) -> str:
    """
    Extract all tables from a PDF and return a single CSV string.
    Returns an empty string if no tables are found.

    This version does NOT use pandas, only the csv module,
    so it works well in AWS Lambda without heavy dependencies.
    """
    all_rows = []

    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            raw_tables = page.extract_tables()
            for table in raw_tables:
                if not table:
                    continue
                # table is a list of rows, each row is a list of cell values
                for row in table:
                    all_rows.append([cell if cell is not None else "" for cell in row])
                # Optional: add a blank row between tables
                # all_rows.append([])

    if not all_rows:
        return ""

    buffer = StringIO()
    writer = csv.writer(buffer)
    for row in all_rows:
        writer.writerow(row)

    return buffer.getvalue()


def extract_pdf(path: str) -> Tuple[str, str]:
    """
    High-level helper: given a PDF path, return (text, tables_csv).
    """
    text = extract_text_from_pdf(path)
    tables_csv = extract_tables_from_pdf(path)
    return text, tables_csv

if __name__ == "__main__":
    # quick manual test
    pdf_path = "sample.pdf"
    text, tables_csv = extract_pdf(pdf_path)
    print("=== TEXT PREVIEW ===")
    print(text[:1000])
    print("\n=== TABLES CSV PREVIEW ===")
    print(text[:1000])

def extract_pdf_from_bytes(pdf_bytes: bytes) -> Tuple[str, str]:
    """
    Helper for environments (like AWS Lambda) where we receive raw PDF bytes.
    Writes bytes to a temporary file, extrcats, then cleans up.
    """
    temp_name = f"/tmp/{uuid.uuid4().hex}.pdf"
    try:
        with open(temp_name, "wb") as f:
            f.write(pdf_bytes)
        return extract_pdf(temp_name)
    finally:
        if os.path.exists(temp_name):
            os.remove(temp_name)