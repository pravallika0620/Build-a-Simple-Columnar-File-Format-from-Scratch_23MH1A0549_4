import struct
import zlib

# Data type codes (must match SPEC.md)
TYPE_INT = 1
TYPE_FLOAT = 2
TYPE_STRING = 3


def read_custom_file(file_path, selected_columns=None):
    """
    Reads a custom columnar file.

    :param file_path: Path to .ccf file
    :param selected_columns: List of column names to read (or None for all)
    :return: Dictionary {column_name: list of values}
    """

    with open(file_path, "rb") as f:
        # -----------------------------
        # 1. Read and validate header
        # -----------------------------
        magic = f.read(4)
        if magic != b"CCF1":
            raise ValueError("Invalid file format")

        version = struct.unpack("<B", f.read(1))[0]
        num_columns = struct.unpack("<H", f.read(2))[0]
        num_rows = struct.unpack("<Q", f.read(8))[0]

        # -----------------------------
        # 2. Read schema
        # -----------------------------
        schema_length = struct.unpack("<I", f.read(4))[0]
        schema_end = f.tell() + schema_length

        schema = []
        while f.tell() < schema_end:
            name_len = struct.unpack("<B", f.read(1))[0]
            name = f.read(name_len).decode("utf-8")
            col_type = struct.unpack("<B", f.read(1))[0]
            schema.append((name, col_type))

        # -----------------------------
        # 3. Read column index
        # -----------------------------
        column_index = []
        for _ in range(num_columns):
            offset, comp_size, raw_size = struct.unpack("<QQQ", f.read(24))
            column_index.append((offset, comp_size, raw_size))

        result = {}

        # -----------------------------
        # 4. Read selected columns
        # -----------------------------
        for i, (col_name, col_type) in enumerate(schema):
            if selected_columns is not None and col_name not in selected_columns:
                continue  # Skip unselected columns

            offset, comp_size, raw_size = column_index[i]

            # Seek directly to column data
            f.seek(offset)
            compressed_data = f.read(comp_size)

            # Decompress column block
            raw_data = zlib.decompress(compressed_data)

            # Decode column data
            if col_type == TYPE_INT:
                values = [
                    v[0] for v in struct.iter_unpack("<i", raw_data)
                ]

            elif col_type == TYPE_FLOAT:
                values = [
                    v[0] for v in struct.iter_unpack("<d", raw_data)
                ]

            elif col_type == TYPE_STRING:
                offsets = [
                    v[0] for v in struct.iter_unpack("<I", raw_data[:num_rows * 4])
                ]
                blob = raw_data[num_rows * 4:]

                values = []
                start = 0
                for end in offsets:
                    values.append(blob[start:end].decode("utf-8"))
                    start = end

            else:
                raise ValueError("Unsupported column type")

            result[col_name] = values

        return result
