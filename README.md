\# NCERT Biology Dataset Explorer



A Python script to explore and validate the NCERT Biology dataset for the RAG Under Pressure project.



\## Features



\- Counts PDF files and physical pages for Class 11 and Class 12.

\- Compares actual PDF page counts with the expected counts in `manifest.json`.

\- Checks whether all expected physical pages have metadata records.

\- Detects duplicate Page IDs and duplicate physical page entries.

\- Reports missing PDF files and invalid page metadata.

\- Supports testing with an alternative or empty PDF directory.



\## Project Structure



```text

RAGUnderPressure/

├── data/

│   ├── manifest.json

│   └── pages.jsonl

├── NCERT\_RAG\_DATA/

│   ├── Class\_11/

│   └── Class\_12/

├── scripts/

│   └── explore\_dataset.py

└── README.md

```



\*\*Note:\*\* The textbook PDFs are not included in this repository. Download them separately using the dataset instructions.



\## Requirements



\- Python 3.12.10

\- PyMuPDF



\## Setup



\### 1. Clone the repository



```bash

git clone <YOUR\_REPOSITORY\_URL>

cd RAGUnderPressure

```



\### 2. Create a virtual environment



```bash

python -m venv .venv

```



\### 3. Activate the virtual environment



\*\*Windows PowerShell:\*\*



```powershell

.venv\\Scripts\\Activate.ps1

```



\### 4. Install the dependency



```bash

python -m pip install pymupdf

```



\### 5. Download the NCERT Biology dataset



Download the PDFs and arrange them according to the dataset setup instructions.



Keep `manifest.json` and `pages.jsonl` in the `data/` directory.



\## Run the Script



From the project root:



```bash

python scripts/explore\_dataset.py

```



The script prints PDF counts, physical page counts, Page ID validation results and any detected issues.



\## Empty-Folder Test



To test missing PDF detection without changing the original dataset:



```powershell

New-Item -ItemType Directory -Force empty\_dataset

python scripts/explore\_dataset.py --pdf-dir empty\_dataset

```



The script should report the missing PDF files while continuing to validate the page metadata.



\## Expected Dataset Results



| Dataset | PDFs | Physical Pages |

|---|---:|---:|

| Class 11 | 19 | 252 |

| Class 12 | 13 | 228 |

| \*\*Total\*\* | \*\*32\*\* | \*\*480\*\* |



Expected Page ID count: \*\*480 unique Page IDs\*\*.



\## Technologies Used



\- Python

\- PyMuPDF

\- JSON

\- pathlib

\- argparse



\## Purpose



This project verifies the structural integrity of the NCERT Biology dataset before it is used in a Retrieval-Augmented Generation (RAG) system.

