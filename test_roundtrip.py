import csv
from csv_to_custom import csv_to_custom
from custom_to_csv import custom_to_csv


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.reader(f))


def test_round_trip():
    input_csv = "sample.csv"
    custom_file = "test.ccf"
    output_csv = "roundtrip.csv"

    # CSV -> Custom
    csv_to_custom(input_csv, custom_file)

    # Custom -> CSV
    custom_to_csv(custom_file, output_csv)

    # Compare original and output CSV
    original = read_csv(input_csv)
    result = read_csv(output_csv)

    assert original == result, "Round-trip conversion failed!"

    print("✅ Round-trip test passed. CSV data is identical.")


if __name__ == "__main__":
    test_round_trip()
