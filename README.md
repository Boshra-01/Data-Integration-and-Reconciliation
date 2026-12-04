# Assessment Data Integration & ETL Pipeline

## 📌 Project Overview
This repository contains a robust, automated data engineering pipeline designed to ingest, clean, integrate, and reshape large-scale educational assessment data. The pipeline transforms raw, fragmented datasets into a standardized wide-format structure, enabling downstream reporting, psychometric item analysis, and data validation.

The project demonstrates advanced data wrangling techniques using **Python**, **Pandas**, and **DuckDB**, including complex multi-table joins, data quality reconciliation, and long-to-wide pivoting.

## 🛠️ Technical Stack
* **Language:** Python 3
* **Data Manipulation:** Pandas, NumPy
* **Query Engine (EDA):** DuckDB (for fast in-memory SQL querying on large CSVs)
* **Environment:** Jupyter Notebook (EDA) / Python Script (Production Pipeline)

## 📂 Data Architecture
The pipeline processes three distinct, large-scale source systems:

1. **Assessment Master File** (`Data#1`): ~693K rows containing student assessment records, test metadata, and raw scores.
2. **Response File** (`Data#2`): ~6.7M rows containing granular student responses at the question level, including correctness flags.
3. **Question Crosswalk** (`Data#3`): Dimensional mapping table that bridges `TestQuestionIdcode` to a standardized `QuestionNum` (Q1-Q28).

## ⚙️ Pipeline Workflow

### 1. Exploratory Data Analysis (EDA)
* Utilized `DuckDB` and `Pandas` to rapidly profile large datasets, identifying schema structures, missing values, and data anomalies (e.g., messy string responses like "Text Entry 1/1").
* Isolated specific assessment criteria (e.g., *Algebra II* English and Spanish versions) from the master file.

### 2. ETL & Data Integration
* **One-to-Many Join:** Merged the Assessment Master file with the 6.7M-row Response file using `TestEntryIDcode`, explicitly enforcing `validate="one_to_many"` to guarantee referential integrity.
* **Many-to-One Join:** Merged the Question Crosswalk to attach the specific question number to each response, enforcing `validate="many_to_one"`.

### 3. Data Transformation & Pivoting
* Engineered a custom formatting rule to append a `+` symbol to the response value for any question marked as correct (`Correct == 1`).
* Pivoted the 6.7M-row long-format response data into a **wide format**, generating discrete columns for `Q1` through `Q28`.
* Re-indexed and standardized column names, ensuring all 28 questions were represented even if a student skipped a question.

### 4. Data Quality & Reconciliation
* **Score Verification:** Aggregated the total number of correct answers per student and compared them against the `Score` column in the original master file.
* **Anomaly Detection:** Programmatically identified and logged discrepancies where the sum of correct responses did not match the recorded raw score.
* Handled missing data (`min_count=1`) to differentiate between a score of 0 and a missing assessment.

## 📊 Final Output
The pipeline outputs a clean, analysis-ready CSV (`Final.csv`) containing:
* Student identifiers and assessment metadata.
* Test Name and Language tags (English & Spanish).
* Reconciled raw scores.
* 28 distinct columns (`Q1` to `Q28`) containing the student's response (appended with `+` if correct).

## 🚀 How to Run
1. Clone the repository.
2. Ensure dependencies are installed: `pip install pandas numpy duckdb`.
3. Place the three raw data files in the root directory.
4. Run the ETL script: `python assessment_pipeline.py`.
5. The final pivoted output will be saved as `Final.csv`.
