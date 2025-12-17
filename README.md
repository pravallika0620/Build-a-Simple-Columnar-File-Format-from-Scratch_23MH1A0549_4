# Build a Simple Columnar File Format from Scratch

##  Project Overview

This project implements a **custom columnar binary file format** inspired by
modern analytical storage formats such as **Apache Parquet** and **ORC**.

Unlike row-based formats (CSV), this format stores data **column-wise**,
enabling:
- Better compression
- Faster analytical queries
- Efficient selective column reads (column pruning)

The project is built completely from scratch to demonstrate a deep
understanding of:
- Binary file layout design
- Metadata management
- Compression
- Offset-based random access
- Low-level data engineering concepts

---

##  Objectives

- Design a binary specification for a columnar file format
- Implement a writer to serialize CSV data into the custom format
- Implement a reader capable of selective column reads
- Support multiple data types
- Enable lossless round-trip conversion (CSV → Custom → CSV)

---

##  Supported Data Types

| Type Code | Data Type |
|----------|-----------|
| 1 | 32-bit Integer (int32) |
| 2 | 64-bit Floating Point (float64) |
| 3 | UTF-8 Encoded String |

---

##  Project Structure

Build-a-Simple-Columnar-File-Format-from-Scratch_23MH1A0549_4
│
├── SPEC.md # Binary format specification
├── README.md # Project documentation
├── writer.py # Columnar file writer
├── reader.py # Columnar file reader with selective reads
├── csv_to_custom.py # CSV → Custom format CLI
├── custom_to_csv.py # Custom format → CSV CLI
├── test_roundtrip.py # Automated round-trip test
├── sample.csv # Sample input CSV

yaml
Copy code

---

##  Format Design Summary

- Data is stored **column-wise**
- Each column is written as a **separate compressed block**
- A binary **header** stores:
  - Schema information
  - Row and column counts
  - Offsets and sizes for each column
- Compression is applied **per column** using `zlib`
- Readers can seek directly to a column using stored offsets

Full format details are available in [`SPEC.md`](SPEC.md).

---

##  Setup Instructions

### Requirements
- Python 3.8 or higher

### Dependencies
This project uses only Python standard libraries:
- `struct`
- `zlib`
- `csv`

No external dependencies are required.

---

##  How to Run the Project

### 1️- Convert CSV → Custom Columnar Format

```bash
python csv_to_custom.py sample.csv data.ccf
Output:

CSV successfully converted to custom columnar format.

2️- Convert Custom Format → CSV
python custom_to_csv.py data.ccf output.csv

Output:
Custom file successfully converted back to CSV.

3️- Run Round-Trip Test
python test_roundtrip.py

Expected output:
Round-trip test passed. CSV data is identical.

4️- Selective Column Read (Column Pruning)
from reader import read_custom_file

data = read_custom_file("data.ccf", selected_columns=["price"])
print(data)

Output:
{'price': [10.5, 20.75, 15.0, 12.25, 30.0]}
- Only the requested column is read
- Other columns are skipped entirely

 Testing & Validation
Automated round-trip test ensures data correctness

Manual selective-read tests verify column pruning

Binary layout validated against the specification

 Technologies Used
Python 3

struct (binary packing/unpacking)

zlib (compression)

CSV standard library

## References

- Mockaroo – Used for generating sample CSV datasets for testing
- "The What, Why, and How of Columnar Databases" – Reference for columnar storage concepts
- Python `struct` module documentation – Used for binary packing and unpacking
- zlib compression library – Used for compressing column data blocks
