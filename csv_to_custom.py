import sys
import csv
from writer import write_custom_file, TYPE_INT, TYPE_FLOAT, TYPE_STRING


def infer_column_type(values):
    """
    Infer column data type from values.
    """
    try:
        for v in values:
            int(v)
        return TYPE_INT
    except:
        pass

    try:
        for v in values:
            float(v)
        return TYPE_FLOAT
    except:
        pass

    return TYPE_STRING


def csv_to_custom(csv_path, output_path):
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        raise ValueError("CSV file is empty")

    columns = []
    data = {}

    for column_name in rows[0].keys():
        values = [row[column_name] for row in rows]
        col_type = infer_column_type(values)

        # Convert values to correct type
        if col_type == TYPE_INT:
            values = [int(v) for v in values]
        elif col_type == TYPE_FLOAT:
            values = [float(v) for v in values]

        columns.append((column_name, col_type))
        data[column_name] = values

    write_custom_file(
        output_path=output_path,
        columns=columns,
        data=data,
        num_rows=len(rows)
    )


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python csv_to_custom.py <input.csv> <output.ccf>")
        sys.exit(1)

    csv_to_custom(sys.argv[1], sys.argv[2])
    print("CSV successfully converted to custom columnar format.")
