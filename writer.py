import struct
import zlib

# Data type codes (must match SPEC.md)
TYPE_INT = 1
TYPE_FLOAT = 2
TYPE_STRING = 3


def write_custom_file(output_path, columns, data, num_rows):
    """
    Writes data to a custom columnar file.

    :param output_path: Output file path (.ccf)
    :param columns: List of (column_name, data_type)
    :param data: Dictionary {column_name: list of values}
    :param num_rows: Number of rows
    """

    with open(output_path, "wb") as f:
        # -----------------------------
        # 1. Write basic header fields
        # -----------------------------
        f.write(b"CCF1")                     # Magic number
        f.write(struct.pack("<B", 1))        # Version
        f.write(struct.pack("<H", len(columns)))  # Number of columns
        f.write(struct.pack("<Q", num_rows)) # Number of rows

        # -----------------------------
        # 2. Build schema section
        # -----------------------------
        schema_bytes = bytearray()

        for col_name, col_type in columns:
            name_bytes = col_name.encode("utf-8")
            schema_bytes += struct.pack("<B", len(name_bytes))
            schema_bytes += name_bytes
            schema_bytes += struct.pack("<B", col_type)

        f.write(struct.pack("<I", len(schema_bytes)))  # Schema length
        f.write(schema_bytes)                          # Schema data

        # -----------------------------
        # 3. Reserve space for column index
        # -----------------------------
        index_start = f.tell()
        f.write(b"\x00" * (len(columns) * 24))  # 24 bytes per column

        column_index = []

        # -----------------------------
        # 4. Write each column block
        # -----------------------------
        for col_name, col_type in columns:
            column_offset = f.tell()

            # Build raw (uncompressed) column data
            if col_type == TYPE_INT:
                raw_data = b"".join(
                    struct.pack("<i", int(v)) for v in data[col_name]
                )

            elif col_type == TYPE_FLOAT:
                raw_data = b"".join(
                    struct.pack("<d", float(v)) for v in data[col_name]
                )

            elif col_type == TYPE_STRING:
                offsets = []
                blob = bytearray()
                current_pos = 0

                for value in data[col_name]:
                    encoded = value.encode("utf-8")
                    blob += encoded
                    current_pos += len(encoded)
                    offsets.append(current_pos)

                raw_data = b"".join(struct.pack("<I", o) for o in offsets) + blob

            else:
                raise ValueError("Unsupported column type")

            # Compress column data
            compressed_data = zlib.compress(raw_data)

            # Write compressed column block
            f.write(compressed_data)

            # Save index entry
            column_index.append((
                column_offset,
                len(compressed_data),
                len(raw_data)
            ))

        # -----------------------------
        # 5. Write column index
        # -----------------------------
        f.seek(index_start)
        for offset, compressed_size, raw_size in column_index:
            f.write(struct.pack("<QQQ", offset, compressed_size, raw_size))
