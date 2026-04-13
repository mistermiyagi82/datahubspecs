# DataPraat Part 1 (Validate & Understand) — Requirements

> **Source:** VALIDATION_FRAMEWORK_COMPLETE_EN.md  
> **Scope:** 48 MVP validation checks across 7 phases  
> **Status:** Part 1 MVP — read-only validation system  

---

## Overview

This requirements document maps the 48 MVP validation checks from the validation framework into concrete, testable requirements for Part 1 implementation. Each requirement includes:
- Framework check ID and name
- User story / problem statement
- Acceptance criteria
- Input/output specification
- Scope note (what's included/excluded)

---

## Phase 1 — File Check (10 checks)

> **Outcome:** PASSED or FAILED — application stops on FAILED  
> **User Story:** "As a data analyst, I need to know if the file can even be opened and read, so I can fix fundamental issues before proceeding."

### 1.1 — File Exists

- **Framework ID:** 1.1
- **Requirement:** System must verify that the uploaded file path is present and accessible
- **Acceptance Criteria:**
  - [ ] System attempts to open the file from provided path
  - [ ] Returns PASSED if file is readable and not locked
  - [ ] Returns FAILED if file does not exist or is inaccessible
  - [ ] Error message specifies: "File not found at [path]" or "File is locked/inaccessible"
- **Input:** File path (string)
- **Output:** { status: "PASSED" | "FAILED", message: string }

### 1.2 — Format Recognition

- **Framework ID:** 1.2
- **Requirement:** System must identify file type as CSV, Excel, XML, JSON, or fixed-width by inspecting both file extension and magic bytes
- **Acceptance Criteria:**
  - [ ] Reads file extension (case-insensitive)
  - [ ] Reads magic bytes (first 4-8 bytes) to verify format
  - [ ] Returns recognized format if both extension and magic match
  - [ ] Returns FAILED if extension/magic mismatch or unrecognized format
  - [ ] Supported formats: CSV, Excel (.xls, .xlsx), XML, JSON, Fixed-Width
- **Input:** File path (string), file stream (binary)
- **Output:** { status: "PASSED" | "FAILED", format: string, message: string }

### 1.3 — Not Empty

- **Framework ID:** 1.3
- **Requirement:** System must verify that the file has content (>0 bytes) and contains at least one data row
- **Acceptance Criteria:**
  - [ ] File size must be > 0 bytes
  - [ ] File must contain at least 1 row (or 1 element for XML/JSON)
  - [ ] Returns FAILED if file is empty or only contains header
  - [ ] Error includes: file size in bytes, row count
- **Input:** File stream (binary)
- **Output:** { status: "PASSED" | "FAILED", filesize_bytes: number, rows: number, message: string }

### 1.4 — Encoding Detection

- **Framework ID:** 1.4
- **Requirement:** System must detect character encoding (UTF-8, Latin-1, etc.) and flag unreadable characters
- **Acceptance Criteria:**
  - [ ] Analyzes first N bytes to detect encoding (UTF-8 BOM, Latin-1 patterns, etc.)
  - [ ] Reports detected encoding (e.g., "UTF-8", "ISO-8859-1")
  - [ ] Flags rows with unreadable/invalid characters
  - [ ] Returns WARNING if encoding issues found with row numbers
  - [ ] Returns PASSED if no encoding issues
- **Input:** File stream (binary)
- **Output:** { status: "PASSED" | "WARNING", encoding: string, errors_at_rows: number[], message: string }

### 1.5 — Delimiter Detection

- **Framework ID:** 1.5
- **Requirement:** System must detect CSV delimiter (comma, semicolon, tab) and verify consistency across all rows
- **Acceptance Criteria:**
  - [ ] Analyzes first N rows to infer delimiter frequency
  - [ ] Verifies delimiter is consistent across all rows
  - [ ] Returns PASSED if consistent delimiter found
  - [ ] Returns FAILED if no consistent delimiter or multiple delimiters detected
  - [ ] Output includes: detected delimiter, row count analyzed
- **Input:** CSV file stream, first N rows (configurable, default 10)
- **Output:** { status: "PASSED" | "FAILED", delimiter: string, analyzed_rows: number, message: string }
- **Scope:** CSV only; other formats skip this check

### 1.6 — Structural Integrity

- **Framework ID:** 1.6
- **Requirement:** System must verify file is not corrupted (valid JSON syntax, valid Excel structure, valid XML structure, etc.)
- **Acceptance Criteria:**
  - [ ] Attempts to parse entire file according to format rules
  - [ ] Returns PASSED if parse succeeds without errors
  - [ ] Returns FAILED if parse fails (syntax error, corruption, etc.)
  - [ ] Error message includes: error type, position (if applicable), suggested fix
- **Input:** File stream, file format (from 1.2)
- **Output:** { status: "PASSED" | "FAILED", error_type: string, position: number | null, message: string }

### 1.7 — File Size

- **Framework ID:** 1.7
- **Requirement:** System must verify file size is within acceptable limits
- **Acceptance Criteria:**
  - [ ] Configurable max size (default 50 MB)
  - [ ] Returns PASSED if file <= max size
  - [ ] Returns FAILED if file > max size
  - [ ] Output includes: actual file size, max allowed size
- **Input:** File stream, max_size_mb (configurable, default 50)
- **Output:** { status: "PASSED" | "FAILED", filesize_mb: number, max_size_mb: number, message: string }

### 1.8 — Column Widths Defined (Fixed-Width)

- **Framework ID:** 1.8
- **Requirement:** System must verify that column position definitions are provided for fixed-width files
- **Acceptance Criteria:**
  - [ ] For fixed-width format, requires column configuration (start/end positions)
  - [ ] Returns PASSED if configuration provided and valid
  - [ ] Returns FAILED if configuration missing or invalid
  - [ ] Error specifies: missing column definitions, invalid position ranges
- **Input:** File format (fixed-width), column configuration (optional)
- **Output:** { status: "PASSED" | "FAILED", columns_defined: number, message: string }
- **Scope:** Fixed-width format only; other formats skip this check

### 1.9 — Repeating Element Determined (XML/YAML)

- **Framework ID:** 1.9
- **Requirement:** System must identify the repeating row element in XML/YAML and verify it's consistently present
- **Acceptance Criteria:**
  - [ ] For XML/YAML, analyzes structure to find repeating elements
  - [ ] Returns PASSED if repeating element found and consistent
  - [ ] Returns FAILED if no repeating element or inconsistent structure
  - [ ] For user-provided XPath: validates that path selects consistent elements
- **Input:** XML/YAML file stream, optional XPath hint
- **Output:** { status: "PASSED" | "FAILED", element_xpath: string, count: number, message: string }
- **Scope:** XML/YAML only; other formats skip this check

### 1.10 — Root Type Recognised (JSON)

- **Framework ID:** 1.10
- **Requirement:** System must verify JSON root element is either an object {} or array []
- **Acceptance Criteria:**
  - [ ] JSON must start with { or [
  - [ ] Returns PASSED if root is valid object or array
  - [ ] Returns FAILED if root is scalar, string, null, or other invalid type
  - [ ] Error specifies: actual root type found
- **Input:** JSON file stream
- **Output:** { status: "PASSED" | "FAILED", root_type: string, message: string }
- **Scope:** JSON/JSONL only; other formats skip this check

---

## Phase 2 — Structure Recognition (13 checks)

> **Outcome:** PASSED or FAILED — application stops on FAILED  
> **User Story:** "As a data analyst, I need to understand the file structure so I can proceed to detailed validation."

### 2.1 — Column Headers Valid

- **Framework ID:** 2.1
- **Requirement:** System must verify that the first row contains valid column names: non-empty, unique, and properly named
- **Acceptance Criteria:**
  - [ ] First row is designated as header row
  - [ ] Every column name is non-empty (no blank headers)
  - [ ] No duplicate column names (case-insensitive comparison)
  - [ ] Returns PASSED if all headers valid
  - [ ] Returns FAILED if: empty header, duplicate names, or missing header row
  - [ ] Error specifies: column number(s), problematic names, suggested fix
- **Input:** Parsed file with first row
- **Output:** { status: "PASSED" | "FAILED", headers: string[], duplicates: { name: string, positions: number[] }[] | null, message: string }
- **Scope:** All formats (CSV, Excel, JSON object arrays, XML elements, etc.)

### 2.2 — Consistent Column Count

- **Framework ID:** 2.2
- **Requirement:** System must verify that every row has the same number of columns as the header
- **Acceptance Criteria:**
  - [ ] Compares column count of each row to header count
  - [ ] Returns PASSED if all rows match header column count
  - [ ] Returns WARNING/FAILED if rows have inconsistent column counts
  - [ ] Error includes: deviating row numbers and actual column counts
  - [ ] Samples provided: show 1-3 rows with issues
- **Input:** Parsed file with header + rows
- **Output:** { status: "PASSED" | "WARNING" | "FAILED", header_columns: number, inconsistent_rows: { row_number: number, column_count: number }[], message: string }
- **Scope:** CSV, fixed-width; other formats skip or adapt

### 2.3 — Empty Rows & Columns

- **Framework ID:** 2.3
- **Requirement:** System must identify completely empty rows and columns
- **Acceptance Criteria:**
  - [ ] Empty row = all cells/fields are null, empty string, or whitespace only
  - [ ] Empty column = all values in that column are null/empty
  - [ ] Returns INFO/WARNING with list of empty rows and columns
  - [ ] Includes: row numbers, column names/indices
- **Input:** Parsed file
- **Output:** { status: "INFO" | "WARNING", empty_rows: number[], empty_columns: { name: string, position: number }[], message: string }

### 2.4 — File Dimensions

- **Framework ID:** 2.4
- **Requirement:** System must report basic file dimensions: total rows (excluding header) and columns
- **Acceptance Criteria:**
  - [ ] Counts total rows and columns from parsed file
  - [ ] Returns INFO with dimensions
  - [ ] Includes: row count, column count, total cell count (optional)
- **Input:** Parsed file
- **Output:** { status: "INFO", rows: number, columns: number, cells: number, message: string }

### 2.5 — Sheets Validated

- **Framework ID:** 2.5
- **Requirement:** System must identify all sheets in Excel/ODS files and validate non-empty sheets
- **Acceptance Criteria:**
  - [ ] Lists all sheet names
  - [ ] Identifies empty vs. non-empty sheets
  - [ ] Returns INFO with sheet summary
  - [ ] Only non-empty sheets proceed to detailed validation
- **Input:** Excel/ODS file
- **Output:** { status: "INFO", sheets: { name: string, rows: number, columns: number, empty: boolean }[], message: string }
- **Scope:** Excel/ODS only; other formats skip this check

### 2.6 — Hidden Rows & Columns

- **Framework ID:** 2.6
- **Requirement:** System must detect hidden rows or columns in Excel/ODS files
- **Acceptance Criteria:**
  - [ ] Scans Excel/ODS metadata for hidden row/column markers
  - [ ] Returns WARNING if hidden rows/columns found
  - [ ] Lists: which rows/columns are hidden, what data they contain
  - [ ] Content is included in validation (hidden or not)
- **Input:** Excel/ODS file with metadata
- **Output:** { status: "WARNING" | "PASSED", hidden_rows: number[], hidden_columns: { name: string, position: number }[], message: string }
- **Scope:** Excel/ODS only; other formats skip this check

### 2.7 — Consistent Array Structure (JSON)

- **Framework ID:** 2.7
- **Requirement:** System must verify that all objects in a JSON array have the same keys
- **Acceptance Criteria:**
  - [ ] For JSON arrays: analyzes structure of all objects
  - [ ] Returns PASSED if all objects have identical key sets
  - [ ] Returns WARNING if objects have missing or extra keys
  - [ ] Identifies: which positions have inconsistent keys
  - [ ] Lists: expected keys, actual keys per object
- **Input:** JSON array
- **Output:** { status: "PASSED" | "WARNING", expected_keys: string[], inconsistent_positions: { position: number, missing_keys: string[], extra_keys: string[] }[], message: string }
- **Scope:** JSON/JSONL only; other formats skip this check

### 2.8 — No Duplicate Key Names (JSON)

- **Framework ID:** 2.8
- **Requirement:** System must verify that JSON objects do not contain duplicate key names
- **Acceptance Criteria:**
  - [ ] Analyzes each JSON object for duplicate keys (case-sensitive)
  - [ ] Returns PASSED if no duplicates
  - [ ] Returns WARNING if duplicates found
  - [ ] Lists: object positions, duplicate key names
- **Input:** JSON file
- **Output:** { status: "PASSED" | "WARNING", duplicates: { position: number, keys: string[] }[], message: string }
- **Scope:** JSON/YAML only; other formats skip this check

### 2.9 — Nesting Depth Acceptable

- **Framework ID:** 2.9
- **Requirement:** System must measure maximum nesting depth in JSON/XML and flag excessive nesting as a potential export error
- **Acceptance Criteria:**
  - [ ] Configurable max nesting depth (default 3)
  - [ ] Measures actual max depth
  - [ ] Returns PASSED if actual <= expected
  - [ ] Returns WARNING if actual > expected with explanation (e.g., "export error indicator")
  - [ ] Includes: actual depth, expected depth
- **Input:** JSON/XML file, max_depth (configurable)
- **Output:** { status: "PASSED" | "WARNING", actual_depth: number, max_depth: number, message: string }
- **Scope:** JSON/XML/YAML only; other formats skip this check

### 2.10 — Merged Cells

- **Framework ID:** 2.10
- **Requirement:** System must detect merged cells in Excel/ODS files as they break parsing
- **Acceptance Criteria:**
  - [ ] Scans Excel/ODS for merged cell ranges
  - [ ] Returns WARNING if merged cells found
  - [ ] Lists: all merged ranges (e.g., A1:C1, D5:D10)
  - [ ] Count of total merged cells
- **Input:** Excel/ODS file metadata
- **Output:** { status: "WARNING" | "PASSED", merged_cells: { range: string, position: string }[], count: number, message: string }
- **Scope:** Excel/ODS only; other formats skip this check

### 2.11 — Formulas in Cells

- **Framework ID:** 2.11
- **Requirement:** System must detect cells containing formulas (not values) as indicators of manual editing
- **Acceptance Criteria:**
  - [ ] Scans all cells for formula markers (=, @, etc. depending on format)
  - [ ] Returns WARNING if formulas found
  - [ ] Lists: cell references, formula examples
  - [ ] Count of total formula cells
  - [ ] Interpretation: "File contains manual edits, not a clean export"
- **Input:** Excel/ODS file
- **Output:** { status: "WARNING" | "PASSED", formula_cells: { reference: string, formula: string }[], count: number, message: string }
- **Scope:** Excel/ODS only; other formats skip this check

### 2.12 — Repeated Header Rows

- **Framework ID:** 2.12
- **Requirement:** System must detect header rows that repeat in the file (common in paginated exports)
- **Acceptance Criteria:**
  - [ ] Compares first row with all subsequent rows to find header repeats
  - [ ] Returns WARNING if header repeats found
  - [ ] Lists: row numbers where header repeats
  - [ ] Interpretation: "Paginated export detected"
  - [ ] Recommends: removing duplicate header rows or re-exporting with single header
- **Input:** Parsed file with headers
- **Output:** { status: "WARNING" | "PASSED", header_repeats_at_rows: number[], count: number, message: string }
- **Scope:** CSV/Excel; other formats skip this check

### 2.13 — Signs of Manual Editing

- **Framework ID:** 2.13
- **Requirement:** System must aggregate checks 2.10, 2.11, 2.6 as indicators of manual work (meta-check)
- **Acceptance Criteria:**
  - [ ] Counts: merged cells (2.10) + formulas (2.11) + hidden rows/columns (2.6)
  - [ ] Returns WARNING if 2+ signs detected
  - [ ] Lists: which signs found
  - [ ] Interpretation: "Multiple signs suggest manual editing, not a clean system export"
  - [ ] Recommendation: "Verify export source or manually audit changes"
- **Input:** Results from checks 2.10, 2.11, 2.6
- **Output:** { status: "WARNING" | "PASSED", signs_found: string[], count: number, message: string }
- **Scope:** Excel/ODS only; other formats skip this check

---

## Phase 3 — Descriptive Statistics (7 checks)

> **Outcome:** Informational, warnings on notable values  
> **User Story:** "As a data analyst, I want to understand what's broadly in the file without making judgments about correctness."

### 3.1 — Fill Rate Per Column

- **Framework ID:** 3.1
- **Requirement:** System must calculate percentage of non-empty values per column
- **Acceptance Criteria:**
  - [ ] For each column: count non-empty cells / total cells
  - [ ] Returns INFO with per-column fill rates
  - [ ] Configurable warning threshold (default 50%)
  - [ ] Returns WARNING if any column < threshold
  - [ ] Includes: column name, fill percentage, empty count
- **Input:** Parsed file
- **Output:** { status: "INFO" | "WARNING", columns: { name: string, fill_rate: number, empty_count: number }[], message: string }

### 3.2 — Data Type Detection

- **Framework ID:** 3.2
- **Requirement:** System must detect dominant data type per column (number, date, text, boolean, mixed)
- **Acceptance Criteria:**
  - [ ] Samples values and infers type (heuristic-based)
  - [ ] Reports: dominant type and percentage (e.g., "number 98%")
  - [ ] Handles edge cases: "mixed" type if multiple types present
  - [ ] Returns INFO with per-column type summary
  - [ ] Includes: type, percentage, minority types (if any)
- **Input:** Parsed file
- **Output:** { status: "INFO", columns: { name: string, dominant_type: string, percentage: number, minority_types: { type: string, percentage: number }[] }[], message: string }

### 3.3 — Uniqueness Per Column

- **Framework ID:** 3.3
- **Requirement:** System must calculate percentage of unique values per column
- **Acceptance Criteria:**
  - [ ] For each column: count unique values / total values
  - [ ] Returns INFO with per-column uniqueness
  - [ ] Interpretation: 100% unique = possible ID column; low = categorical/lookup
  - [ ] Includes: column name, unique count, unique percentage
- **Input:** Parsed file
- **Output:** { status: "INFO", columns: { name: string, unique_count: number, unique_percentage: number }[], message: string }

### 3.4 — Most Frequent Values

- **Framework ID:** 3.4
- **Requirement:** System must identify top 5 most frequent values per column
- **Acceptance Criteria:**
  - [ ] For each column: ranks values by frequency
  - [ ] Returns top 5 (or fewer if < 5 unique)
  - [ ] Includes: value, count, percentage
  - [ ] Helps recognize value lists, defaults, or errors
- **Input:** Parsed file
- **Output:** { status: "INFO", columns: { name: string, top_values: { value: string, count: number, percentage: number }[] }[], message: string }

### 3.5 — Numeric Statistics

- **Framework ID:** 3.5
- **Requirement:** System must calculate min, max, mean, median, stddev for numeric columns
- **Acceptance Criteria:**
  - [ ] For each numeric column: calculate statistical measures
  - [ ] Returns INFO with statistics
  - [ ] Handles: nulls (exclude), negative values (include), decimals (preserve)
  - [ ] Includes: min, max, mean, median, stddev, count
- **Input:** Parsed file
- **Output:** { status: "INFO", columns: { name: string, count: number, min: number, max: number, mean: number, median: number, stddev: number }[], message: string }

### 3.6 — Date Range

- **Framework ID:** 3.6
- **Requirement:** System must identify earliest and latest date and calculate span for date columns
- **Acceptance Criteria:**
  - [ ] For each date column: identify min and max dates
  - [ ] Calculate span in days/months/years
  - [ ] Returns INFO with date range
  - [ ] Handles: different date formats, nulls (exclude)
  - [ ] Includes: earliest date, latest date, span (human-readable)
- **Input:** Parsed file
- **Output:** { status: "INFO", columns: { name: string, earliest_date: string, latest_date: string, span_days: number, span_years: number }[], message: string }

### 3.7 — Text Length

- **Framework ID:** 3.7
- **Requirement:** System must calculate shortest, longest, and average length for text columns
- **Acceptance Criteria:**
  - [ ] For each text column: measure character length of each value
  - [ ] Returns INFO with length statistics
  - [ ] Handles: nulls (exclude), Unicode (count characters, not bytes)
  - [ ] Includes: min length, max length, average length
  - [ ] Returns WARNING if max length > configurable threshold (default 2048)
- **Input:** Parsed file
- **Output:** { status: "INFO" | "WARNING", columns: { name: string, min_length: number, max_length: number, avg_length: number }[], message: string }

---

## Phase 4 — Content Validation (12 MVP checks)

> **Outcome:** ERROR per cell/row, WARNING per column  
> **User Story:** "As a data analyst, I need to know if the actual data values are correct and meet business rules."

### 4.1 — Empty and Seemingly Filled Cells

- **Framework ID:** 4.1
- **Requirement:** System must detect empty cells (null, empty string, whitespace-only) and flag them
- **Acceptance Criteria:**
  - [ ] Identifies: NULL, empty string "", whitespace-only ("   "), "n/a", "NA", etc.
  - [ ] Per column: reports empty count and percentage
  - [ ] Returns WARNING if empty cells found with row numbers
  - [ ] Distinguishes: truly empty vs. whitespace-only (separate counts)
  - [ ] Includes: column name, empty count, affected rows (sample)
- **Input:** Parsed file
- **Output:** { status: "INFO" | "WARNING", columns: { name: string, empty_count: number, whitespace_only_count: number, affected_rows: number[] }[], message: string }

### 4.2 — Required Columns Always Filled

- **Framework ID:** 4.2
- **Requirement:** System must verify that designated required columns are never empty
- **Acceptance Criteria:**
  - [ ] Takes list of required columns (user-provided or schema-inferred)
  - [ ] For each required column: checks for null/empty values
  - [ ] Returns ERROR if any required column has empty cells
  - [ ] Lists: column name, empty row numbers, empty count
  - [ ] Blocks progression to next step on ERROR (hard gate)
- **Input:** Parsed file, required_columns: string[]
- **Output:** { status: "PASSED" | "ERROR", columns: { name: string, empty_rows: number[], message: string }[], message: string }

### 4.3 — Correct Value Type in Each Column

- **Framework ID:** 4.3
- **Requirement:** System must verify that column values match expected type (number, date, text, boolean)
- **Acceptance Criteria:**
  - [ ] Takes type expectation per column (from schema or Phase 3 detection)
  - [ ] For each value: checks type matching
  - [ ] Returns ERROR if type mismatch found
  - [ ] Lists: column name, problem rows, offending values, expected type
  - [ ] Handles: "123" vs 123 distinction (string vs. number)
- **Input:** Parsed file, column_types: { column_name: string, type: string }[]
- **Output:** { status: "PASSED" | "ERROR", columns: { name: string, type: string, errors: { row: number, value: string, message: string }[] }[], message: string }

### 4.4 — Valid and Consistent Dates

- **Framework ID:** 4.4
- **Requirement:** System must verify date values are syntactically valid and format is consistent
- **Acceptance Criteria:**
  - [ ] For each date column: checks format validity
  - [ ] Detects format (YYYY-MM-DD, DD/MM/YYYY, etc.)
  - [ ] Returns WARNING/ERROR if: invalid date (e.g., 2024-13-45), future/unrealistic dates
  - [ ] Flags format inconsistency (e.g., mixed DD/MM and MM/DD)
  - [ ] Lists: invalid dates with row numbers, detected formats
- **Input:** Parsed file
- **Output:** { status: "PASSED" | "WARNING" | "ERROR", columns: { name: string, detected_format: string, invalid_rows: { row: number, value: string, issue: string }[], future_dates_count: number }[], message: string }

### 4.5 — Numbers Without Formatting Noise

- **Framework ID:** 4.5
- **Requirement:** System must detect currency symbols, comma/dot confusion, and other formatting that prevents numeric processing
- **Acceptance Criteria:**
  - [ ] For each numeric column: checks for symbols (€, $, £, etc.)
  - [ ] Detects comma/dot confusion (1.234 vs 1,234)
  - [ ] Returns ERROR if symbols/formatting present and cannot be parsed
  - [ ] Lists: affected rows, formatting found, parsed value
  - [ ] Includes: row numbers, problematic values, suggested fix
- **Input:** Parsed file
- **Output:** { status: "PASSED" | "ERROR", columns: { name: string, formatting_issues: { row: number, value: string, issue: string }[] }[], message: string }

### 4.11 — Value on Allowed List

- **Framework ID:** 4.11
- **Requirement:** System must verify values fall within expected fixed list (enum validation)
- **Acceptance Criteria:**
  - [ ] Takes allowed values per column (from schema or user-defined)
  - [ ] For each value: checks membership in allowed list
  - [ ] Returns WARNING if unknown values found
  - [ ] Lists: column name, unknown values, count, affected rows (sample)
  - [ ] Examples: "status" should be OPEN/CLOSED/PENDING only
- **Input:** Parsed file, allowed_values: { column_name: string, values: string[] }[]
- **Output:** { status: "PASSED" | "WARNING", columns: { name: string, allowed_values: string[], unknown_values: string[], affected_rows: number[] }[], message: string }

### 4.12 — Value Outside Allowed Range

- **Framework ID:** 4.12
- **Requirement:** System must verify numeric/date values fall within min–max range
- **Acceptance Criteria:**
  - [ ] Takes min/max per column (from schema or business rule)
  - [ ] For each value: checks if in range [min, max]
  - [ ] Returns ERROR if out-of-range values found
  - [ ] Lists: column name, out-of-range rows, values
  - [ ] Examples: age should be 0–150, negative amounts illogical
- **Input:** Parsed file, ranges: { column_name: string, min: number, max: number }[]
- **Output:** { status: "PASSED" | "ERROR", columns: { name: string, min: number, max: number, out_of_range_rows: { row: number, value: number }[] }[], message: string }

### 4.13 — Duplicate Rows and Keys

- **Framework ID:** 4.13
- **Requirement:** System must detect fully identical rows and duplicate values in ID columns
- **Acceptance Criteria:**
  - [ ] Compares all rows for exact duplication
  - [ ] For designated ID columns: checks for duplicates
  - [ ] Returns WARNING for fully identical rows with count
  - [ ] Returns ERROR for duplicate IDs
  - [ ] Lists: row numbers of duplicates, duplicate key values
  - [ ] Includes: first occurrence, all occurrences
- **Input:** Parsed file, id_columns: string[]
- **Output:** { status: "PASSED" | "WARNING" | "ERROR", duplicate_rows: { rows: number[], count: number }[], duplicate_ids: { column: string, value: string, rows: number[] }[], message: string }

### 4.16 — Known Placeholder and Default Values

- **Framework ID:** 4.16
- **Requirement:** System must detect known system values for "unknown" (1900-01-01, 999, "unknown", "n/a", etc.)
- **Acceptance Criteria:**
  - [ ] Maintains list of placeholder values per column type
  - [ ] Dates: 1900-01-01, 9999-12-31, 0000-00-00
  - [ ] Numbers: 999, -1, 0
  - [ ] Text: "unknown", "n/a", "test", "xxx", "temp"
  - [ ] Returns WARNING if placeholders found with count
  - [ ] Lists: column name, placeholder values, count per value
  - [ ] Interpretation: "These values indicate incomplete data or defaults"
- **Input:** Parsed file
- **Output:** { status: "PASSED" | "WARNING", columns: { name: string, placeholders: { value: string, count: number, rows_sample: number[] }[] }[], message: string }

### 4.17 — Number Notation Ambiguity

- **Framework ID:** 4.17 (NL-specific)
- **Requirement:** System must detect Dutch vs. international number notation confusion (1.234 = 1234 in NL, but 1.234 in EN)
- **Acceptance Criteria:**
  - [ ] For numeric columns: analyzes decimal notation patterns
  - [ ] Detects if predominantly Dutch (comma = decimal, dot = thousands) or international
  - [ ] Returns WARNING if ambiguous notation found
  - [ ] Lists: affected columns, detected pattern, confidence, sample values
  - [ ] Recommendation: "Clarify notation or use unambiguous format (e.g., 1234.56)"
- **Input:** Parsed file
- **Output:** { status: "PASSED" | "WARNING", columns: { name: string, detected_notation: string, confidence: number, ambiguous_samples: string[] }[], message: string }

### 4.18 — Leading Zeros Lost

- **Framework ID:** 4.18 (NL-specific)
- **Requirement:** System must detect columns that should be text but are stored as numbers (losing leading zeros)
- **Acceptance Criteria:**
  - [ ] For columns expected to be text (postal code, BSN, etc.): checks if stored as number
  - [ ] Verifies against expected length (postal code = 4 digits, BSN = 9 digits)
  - [ ] Returns ERROR if leading zeros lost
  - [ ] Lists: column name, expected length, actual lengths found, affected rows
  - [ ] Example: postal code "0162" becomes 162 (leading zero lost)
- **Input:** Parsed file, text_columns: { name: string, expected_length: number }[]
- **Output:** { status: "PASSED" | "ERROR", columns: { name: string, expected_length: number, short_values: { value: string, row: number }[] }[], message: string }

### 4.19 — Inconsistent Spelling and Whitespace

- **Framework ID:** 4.19
- **Requirement:** System must detect spelling/capitalization/whitespace variations of the same value
- **Acceptance Criteria:**
  - [ ] For text columns: groups similar values (case-insensitive, trim whitespace)
  - [ ] Identifies variants of the same intended value
  - [ ] Returns WARNING if variations found
  - [ ] Lists: column name, variants (e.g., "Amsterdam", "amsterdam", "AMSTERDAM", "Amsterdam "), count per variant
  - [ ] Interpretation: "These may be data entry errors or intentional variations"
- **Input:** Parsed file
- **Output:** { status: "PASSED" | "WARNING", columns: { name: string, variants: { canonical: string, variants: string[], count: number }[] }[], message: string }

---

## Phase 5 — Consistency Checks (2 MVP checks)

> **Outcome:** ERROR per row per violated rule  
> **User Story:** "As a data analyst, I need to know if relationships between fields hold true (dates in order, amounts add up, etc.)."

### 5.1 — Dates in Logical Order

- **Framework ID:** 5.1
- **Requirement:** System must verify start date <= end date for date range columns
- **Acceptance Criteria:**
  - [ ] Takes start/end date column pairs (from schema)
  - [ ] For each row: checks start_date <= end_date
  - [ ] Returns ERROR if chronology violated
  - [ ] Lists: row numbers, start date, end date, issue
  - [ ] Example: start_date=2024-10-01, end_date=2024-09-15 → ERROR
- **Input:** Parsed file, date_pairs: { start_column: string, end_column: string }[]
- **Output:** { status: "PASSED" | "ERROR", violations: { start_column: string, end_column: string, rows: { row: number, start_date: string, end_date: string }[] }[], message: string }

### 5.2 — Amounts Add Up

- **Framework ID:** 5.2
- **Requirement:** System must verify that totals equal the sum of parts (P × Q = Total formulas)
- **Acceptance Criteria:**
  - [ ] Takes formula definition (e.g., "total_column = quantity × unit_price")
  - [ ] For each row: calculates expected total
  - [ ] Compares to actual total value
  - [ ] Returns ERROR if deviation > configurable threshold (default 0.01 for currency)
  - [ ] Lists: row numbers, calculated total, actual total, difference
- **Input:** Parsed file, formula: { total_column: string, factors: string[] }[]
- **Output:** { status: "PASSED" | "ERROR", violations: { row: number, calculated: number, actual: number, difference: number }[], message: string }

---

## Phase 6 — Statistical Analysis (2 MVP checks)

> **Outcome:** WARNING per finding  
> **User Story:** "As a data analyst, I want to discover hidden anomalies that can't be captured in explicit rules."

### 6.1 — Statistical Distribution and Outliers

- **Framework ID:** 6.1
- **Requirement:** System must detect numeric values that are statistical outliers (IQR or 3-sigma rule)
- **Acceptance Criteria:**
  - [ ] For numeric columns: calculates distribution (IQR or stddev)
  - [ ] Uses configurable outlier detection method (IQR default: values < Q1-1.5×IQR or > Q3+1.5×IQR)
  - [ ] Returns WARNING if outliers found
  - [ ] Lists: column name, outlier values, row numbers, statistical justification
  - [ ] Example: salary values of €980k, €1.2M, €2.1M detected as outliers
- **Input:** Parsed file, outlier_method: string (default "iqr"), sensitivity: number
- **Output:** { status: "PASSED" | "WARNING", columns: { name: string, outlier_method: string, outliers: { value: number, row: number, z_score: number }[] }[], message: string }

### 6.6 — Homogeneity Detection

- **Framework ID:** 6.6
- **Requirement:** System must detect when one value is dominant (>80%) in a column where variation is expected
- **Acceptance Criteria:**
  - [ ] For each column: calculates frequency of most common value
  - [ ] Configurable threshold (default 80%)
  - [ ] Returns WARNING if dominant value > threshold
  - [ ] Lists: column name, dominant value, percentage, count
  - [ ] Interpretation: "Possibly a default value, test data, or data quality issue"
  - [ ] Example: "date_of_birth" is "1990-01-01" for 94% of rows → suggests copy/paste error
- **Input:** Parsed file, homogeneity_threshold: number (default 80)
- **Output:** { status: "PASSED" | "WARNING", columns: { name: string, dominant_value: string, percentage: number, count: number, total: number }[], message: string }

---

## Phase 7 — Intelligent Analysis (2 MVP checks)

> **Outcome:** Explanatory report with score and suggestions  
> **User Story:** "As a data analyst, I want AI-driven insights that go beyond explicit rule checking."

### 7.1 — Semantic Column Interpretation

- **Framework ID:** 7.1
- **Requirement:** System must use LLM to identify what each column likely contains based on column name and sample values
- **Acceptance Criteria:**
  - [ ] For each column: submits name + sample values to LLM
  - [ ] LLM returns semantic interpretation
  - [ ] Returns INFO with interpretation per column
  - [ ] Example: "ref_nr" appears to be an internal order number
  - [ ] Low confidence: note that interpretation is AI-assisted
- **Input:** Parsed file (columns + sample rows), LLM client
- **Output:** { status: "INFO", columns: { name: string, likely_type: string, interpretation: string, confidence: string }[], message: string }

### 7.5 — Data Quality Score

- **Framework ID:** 7.5
- **Requirement:** System must generate an overall data quality score (0–100) with summary explanation
- **Acceptance Criteria:**
  - [ ] Aggregates findings from all phases (error count, warning count, info items)
  - [ ] Weights findings: errors > warnings > info
  - [ ] Calculates score: 100 - (errors×10 + warnings×3 + info×0.5)
  - [ ] Returns INFO with score 0–100 and summary
  - [ ] Summary includes: top issues, recommendation for use
  - [ ] Score interpretation: 80-100 = ready, 60-80 = review needed, <60 = needs remediation
- **Input:** Aggregated findings from all phases
- **Output:** { status: "INFO", quality_score: number, summary: string, top_issues: string[], recommendation: string }

---

## Reporting Requirements

### Report Status Values

- **report.status:** APPROVED | APPROVED_WITH_WARNINGS | REJECTED
- **phase.status:** PASSED | WARNINGS | FAILED | SKIPPED
- **finding.severity:** ERROR | WARNING | INFO

### Report Structure (JSON)

**Report object** must include:
- `report.file` — File name
- `report.generated_at` — ISO 8601 timestamp
- `report.status` — Overall verdict
- `report.summary` — Human-friendly explanation
- `report.totals.errors` — Total ERROR findings
- `report.totals.warnings` — Total WARNING findings
- `report.totals.info` — Total INFO findings
- `report.phases[]` — Array of phase results

**Phase object** must include:
- `phase` — Phase number (1-7)
- `name` — Phase name
- `status` — Phase result (PASSED | WARNINGS | FAILED | SKIPPED)
- `summary` — Explanation
- `statistics` — Phase-specific stats
- `findings[]` — Array of findings

**Finding object** must include:
- `severity` — ERROR | WARNING | INFO
- `check_id` — Framework check ID (e.g., 4.5)
- `column` — Relevant column name or null
- `description` — Human-friendly description
- `details` — Technical details (free-form)
- `rows[]` — Array of affected row numbers

---

## Acceptance Criteria Summary

When all 48 MVP requirements are implemented:

- [ ] **Phase 1 (10 checks):** File can be opened, format recognized, structure intact
- [ ] **Phase 2 (13 checks):** File structure understood (headers valid, columns consistent)
- [ ] **Phase 3 (7 checks):** Descriptive statistics calculated (fill rate, types, ranges)
- [ ] **Phase 4 (12 MVP checks):** Content validation passed (types, ranges, duplicates, placeholders)
- [ ] **Phase 5 (2 MVP checks):** Consistency rules verified (dates in order, amounts add up)
- [ ] **Phase 6 (2 MVP checks):** Statistical anomalies detected (outliers, homogeneity)
- [ ] **Phase 7 (2 MVP checks):** AI insights generated (semantic interpretation, quality score)
- [ ] **All results** tagged with quality_status for downstream use in Parts 2 & 3
- [ ] **Full JSON report** generated with all findings, summary, and recommendations

---

**Last updated:** 2026-04-13
