# Custom Columnar File Format (CCF)

## 1. Overview

The Custom Columnar File Format (CCF) is a simplified analytical columnar
storage format inspired by Apache Parquet and ORC.

Unlike row-based formats such as CSV, CCF stores data column-wise, allowing
better compression and faster analytical queries. Each column is written
as a separate compressed block, and metadata stored in the file header
allows direct access to individual columns without scanning the entire file.

This design enables efficient selective column reads (column pruning),
which is a core requirement for high-performance analytical systems.

---

## 2. Endianness

All numeric values in this file format are stored using **Little-Endian**
byte order for consistency across platforms.

---

## 3. High-Level File Layout

The file is laid out sequentially as shown below:

+---------------------------+
| File Header |
+---------------------------+
| Column Block 1 |
| (Compressed) |
+---------------------------+
| Column Block 2 |
| (Compressed) |
+---------------------------+
| ... |
+---------------------------+
| Column Block N |
| (Compressed) |
+---------------------------+


---

## 4. File Header Structure

The file header contains all metadata required to interpret and read the
columnar data efficiently.

| Field Name | Size | Type | Description |
|-----------|------|------|------------|
| Magic Number | 4 bytes | ASCII | Constant value `CCF1` |
| Version | 1 byte | uint8 | Format version (currently 1) |
| Number of Columns | 2 bytes | uint16 | Total number of columns |
| Number of Rows | 8 bytes | uint64 | Total number of rows |
| Schema Length | 4 bytes | uint32 | Size of schema section in bytes |
| Schema | Variable | bytes | Column definitions |
| Column Index | Variable | bytes | Offsets and sizes for column blocks |

---

## 5. Schema Definition

The schema defines the structure of the table and is stored in the header.
Each column entry is written sequentially.

### Schema Entry Layout

| Field Name | Size | Type | Description |
|-----------|------|------|------------|
| Column Name Length | 1 byte | uint8 | Length of column name |
| Column Name | Variable | UTF-8 | Column name |
| Data Type | 1 byte | uint8 | Column data type |

### Supported Data Types

| Type Code | Data Type |
|----------|-----------|
| 1 | 32-bit Integer (int32) |
| 2 | 64-bit Floating Point (float64) |
| 3 | UTF-8 Encoded String |

---

## 6. Column Index Structure

Immediately after the schema, the header contains a column index table.
Each column has exactly one index entry.

### Column Index Entry Layout

| Field Name | Size | Type | Description |
|-----------|------|------|------------|
| Column Offset | 8 bytes | uint64 | Byte offset to column data block |
| Compressed Size | 8 bytes | uint64 | Size of compressed column block |
| Uncompressed Size | 8 bytes | uint64 | Size before compression |

The column index allows a reader to seek directly to any column block in
the file, enabling efficient selective reads.

---

## 7. Column Data Storage

Each column is stored as a single contiguous compressed data block.

### 7.1 Integer and Floating-Point Columns

- Integer columns store values as sequential 32-bit signed integers.
- Floating-point columns store values as sequential 64-bit IEEE 754 doubles.
- Raw binary values are compressed using the **zlib** compression algorithm.

---

### 7.2 String Columns

String columns are stored using a two-part structure:

1. **Offsets Array**  
   An array of `uint32` values, one per row, indicating the end position of
   each string in the string data blob.

2. **String Data Blob**  
   A concatenated sequence of UTF-8 encoded string bytes.

This layout avoids the need for delimiters and allows efficient string
reconstruction without scanning the entire block.

The offsets array and string data blob are concatenated and compressed as
a single column block using zlib.

---

## 8. Compression

- Each column block is compressed independently using **zlib**.
- Compression metadata is stored in the column index.
- Only selected columns are decompressed during read operations.

---

## 9. Selective Column Reads

The column index enables efficient column pruning:

- The reader reads the file header and column index.
- For requested columns, the reader seeks directly to the stored offsets.
- Only the required compressed blocks are read and decompressed.
- Unselected columns are skipped entirely.

This provides a significant performance advantage over row-based formats
such as CSV.

---

## 10. Design Goals

The design of CCF focuses on:

- Efficient analytical reads
- Reduced I/O through column pruning
- Simple and clear binary layout
- Independent column compression
- Ease of implementation and extension
