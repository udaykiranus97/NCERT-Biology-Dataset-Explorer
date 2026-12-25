
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import pymupdf


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = PROJECT_ROOT / "data" / "manifest.json"
PAGES_PATH = PROJECT_ROOT / "data" / "pages.jsonl"


def load_data():
    """Load chapter metadata and page metadata."""

    with open(MANIFEST_PATH, "r", encoding="utf-8") as file:
        manifest = json.load(file)

    documents = manifest["documents"]
    pages = []

    with open(PAGES_PATH, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                pages.append(json.loads(line))
            except json.JSONDecodeError as error:
                print(f"Invalid JSON in pages.jsonl, line {line_number}: {error}")

    return documents, pages


def get_pdf_path(document, pdf_root):
    """Build the PDF path using its manifest relative path."""

    relative_path = Path(document["relative_path"])

    # Remove the original NCERT_RAG_DATA folder name.
    parts = relative_path.parts
    if parts and parts[0] == "NCERT_RAG_DATA":
        relative_path = Path(*parts[1:])

    return pdf_root / relative_path


def validate_dataset(pdf_root):
    documents, pages = load_data()

    document_ids = {doc["document_id"] for doc in documents}

    # Track actual PDF counts and pages.
    class_stats = defaultdict(lambda: {"pdfs": 0, "pages": 0})
    errors = []

    print("\n========== PDF VALIDATION ==========")

    for document in documents:
        document_id = document["document_id"]
        class_number = document["class"]
        expected_pages = document["physical_page_count"]

        pdf_path = get_pdf_path(document, pdf_root)

        if not pdf_path.exists():
            errors.append(f"Missing PDF: {pdf_path}")
            continue

        try:
            with pymupdf.open(pdf_path) as pdf:
                actual_pages = pdf.page_count
        except Exception as error:
            errors.append(f"Could not open {pdf_path}: {error}")
            continue

        class_stats[class_number]["pdfs"] += 1
        class_stats[class_number]["pages"] += actual_pages

        if actual_pages != expected_pages:
            errors.append(
                f"Page count mismatch: {document['pdf_filename']} "
                f"(expected {expected_pages}, found {actual_pages})"
            )

    # Print class-wise PDF results.
    total_pdfs = 0
    total_actual_pages = 0

    for class_number in sorted(class_stats):
        stats = class_stats[class_number]

        print(
            f"Class {class_number}: "
            f"{stats['pdfs']} PDFs, {stats['pages']} actual pages"
        )

        total_pdfs += stats["pdfs"]
        total_actual_pages += stats["pages"]

    print(f"TOTAL: {total_pdfs} PDFs, {total_actual_pages} actual pages")

    # Count expected PDFs and pages from the manifest.
    expected_pdfs = len(documents)
    expected_total_pages = sum(
        doc["physical_page_count"] for doc in documents
    )

    print(
        f"MANIFEST: {expected_pdfs} PDFs, "
        f"{expected_total_pages} expected pages"
    )

    # Validate Page IDs and physical page mappings.
    print("\n========== PAGE ID VALIDATION ==========")

    page_id_counts = Counter()
    page_location_counts = Counter()
    pages_by_document = defaultdict(set)

    for page in pages:
        page_id = page.get("page_id")
        document_id = page.get("document_id")
        physical_page = page.get("physical_page_number")

        if not page_id or not document_id or not isinstance(physical_page, int):
            errors.append(f"Invalid page record: {page}")
            continue

        page_id_counts[page_id] += 1

        if document_id not in document_ids:
            errors.append(
                f"Unknown document ID in page metadata: {document_id}"
            )
            continue

        location = (document_id, physical_page)
        page_location_counts[location] += 1
        pages_by_document[document_id].add(physical_page)

        expected_pages = next(
            doc["physical_page_count"]
            for doc in documents
            if doc["document_id"] == document_id
        )

        if physical_page < 1 or physical_page > expected_pages:
            errors.append(
                f"Invalid physical page {physical_page} "
                f"for document {document_id}"
            )

    # Check duplicate Page IDs.
    for page_id, count in page_id_counts.items():
        if count > 1:
            errors.append(f"Duplicate Page ID: {page_id} ({count} entries)")

    # Check duplicate document/page mappings.
    for location, count in page_location_counts.items():
        if count > 1:
            errors.append(
                f"Duplicate page entry: {location[0]}, "
                f"physical page {location[1]} ({count} entries)"
            )

    # Check that every expected physical page has a record.
    for document in documents:
        document_id = document["document_id"]
        expected_pages = document["physical_page_count"]

        for page_number in range(1, expected_pages + 1):
            location = (document_id, page_number)

            if page_location_counts[location] == 0:
                errors.append(
                    f"Missing page record: {document_id}, "
                    f"physical page {page_number}"
                )

    unique_page_ids = len(page_id_counts)

    print(f"Page metadata records: {len(pages)}")
    print(f"Unique Page IDs: {unique_page_ids}")
    print(f"Expected physical pages: {expected_total_pages}")

    # Final report.
    print("\n========== VALIDATION RESULTS ==========")

    if errors:
        print(f"Found {len(errors)} problem(s):")

        for error in errors:
            print(f"- {error}")
    else:
        print("No missing PDFs, page-count mismatches,")
        print("missing page records or duplicate entries found.")

    print("\n========== SUMMARY ==========")
    print(f"PDFs found: {total_pdfs}/{expected_pdfs}")
    print(f"Actual PDF pages: {total_actual_pages}")
    print(f"Unique Page IDs: {unique_page_ids}")

    if errors:
        print("STATUS: ISSUES FOUND")
    else:
        print("STATUS: ALL CHECKS PASSED")


def main():
    parser = argparse.ArgumentParser(
        description="Explore and validate the NCERT Biology dataset."
    )

    parser.add_argument(
        "--pdf-dir",
        default="NCERT_RAG_DATA",
        help="PDF folder path, relative to the project root or absolute."
    )

    args = parser.parse_args()

    pdf_root = Path(args.pdf_dir)

    if not pdf_root.is_absolute():
        pdf_root = PROJECT_ROOT / pdf_root

    validate_dataset(pdf_root)


if __name__ == "__main__":
    main()
