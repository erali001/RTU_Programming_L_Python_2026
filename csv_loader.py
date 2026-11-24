"""CSV file loading and duplicate detection."""

import csv
import os

from validator import validate_row, to_record


def parse_files(paths: list[str], airports: set[str]) -> tuple[list[dict], list[str]]:
    records = []
    errors = []
    seen = set()

    for path in paths:
        filename = os.path.basename(path)

        with open(path, "r", encoding="utf-8-sig", newline="") as file:
            reader = csv.reader(file)

            # Skip the header.
            next(reader, None)

            for fields in reader:
                line_number = reader.line_num

                if not fields:
                    continue

                if fields[0].strip().startswith("#"):
                    continue

                error_code = validate_row(fields, airports)

                if error_code is not None:
                    errors.append(
                        f"{filename}:{line_number}: {error_code} | Invalid row"
                    )
                    continue

                record = to_record(fields)
                duplicate_key = (
                    record["flight_id"],
                    record["departure_datetime"],
                )

                if duplicate_key in seen:
                    errors.append(
                        f"{filename}:{line_number}: DUPLICATE_FLIGHT | Duplicate flight"
                    )
                    continue

                seen.add(duplicate_key)
                records.append(record)

    return records, errors
