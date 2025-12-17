import sys
import csv
from reader import read_custom_file


def custom_to_csv(input_path, output_path):
    # Read all columns from custom file
    data = read_custom_file(input_path)

    if not data:
        raise ValueError("No data found in custom file")

    column_names = list(data.keys())
    num_rows = len(next(iter(data.values())))

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        # Write header
        writer.writerow(column_names)

        # Write rows
        for i in range(num_rows):
            row = [data[col][i] for col in column_names]
            writer.writerow(row)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python custom_to_csv.py <input.ccf> <output.csv>")
        sys.exit(1)

    custom_to_csv(sys.argv[1], sys.argv[2])
    print("Custom file successfully converted back to CSV.")
