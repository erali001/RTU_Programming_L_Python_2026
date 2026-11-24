"""Command-line flight parser and query tool."""

import argparse
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

from validator import load_airports
from csv_loader import parse_files
from query import run_queries

STUDENT_ID = "251ADB042"
FIRST_NAME = "ERALI"
LAST_NAME = "KHURRAMOV"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Flight CSV parser and JSON query tool"
    )

    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("-i", metavar="CSV_FILE")
    source.add_argument("-d", metavar="CSV_FOLDER")
    source.add_argument("-j", metavar="JSON_DATABASE")

    parser.add_argument("-a", metavar="AIRPORTS_FILE")
    parser.add_argument("-o", metavar="OUTPUT_JSON")
    parser.add_argument("-q", metavar="QUERY_JSON")
    parser.add_argument("-r", metavar="RESPONSE_FOLDER")

    args = parser.parse_args(argv)

    if args.j and args.o:
        parser.error("-o cannot be used with -j")

    if (args.i or args.d) and not args.a:
        parser.error("-a is required with -i and -d")

    if args.j and args.a:
        pass

    logger = logging.getLogger("flight_parser")
    handler = None

    try:
        if args.i or args.d:
            if args.i:
                paths = [args.i]
                if not os.path.isfile(args.i):
                    raise RuntimeError(f"CSV file not found: {args.i}")
            else:
                if not os.path.isdir(args.d):
                    raise RuntimeError(f"CSV folder not found: {args.d}")

                paths = sorted(
                    str(path) for path in Path(args.d).glob("*.csv") if path.is_file()
                )

                if not paths:
                    raise RuntimeError("No CSV files found in folder")

            airports = load_airports(args.a)
            records, errors = parse_files(paths, airports)

            output_path = Path(args.o) if args.o else Path("db.json")

            if not output_path.parent.exists():
                raise RuntimeError("Output folder does not exist")

            with output_path.open("w", encoding="utf-8") as file:
                json.dump(records, file, indent=2)

            log_path = output_path.parent / "errors.log"

            logger.setLevel(logging.WARNING)
            logger.propagate = False
            handler = logging.FileHandler(log_path, encoding="utf-8")
            handler.setFormatter(
                logging.Formatter(
                    "%(asctime)s %(levelname)s %(message)s",
                    datefmt="%Y-%m-%d %H:%M:%S",
                )
            )
            logger.addHandler(handler)

            for error in errors:
                logger.warning(error)

            handler.flush()

        else:
            database_path = Path(args.j)

            if not database_path.is_file():
                raise RuntimeError(f"JSON database not found: {args.j}")

            with database_path.open("r", encoding="utf-8") as file:
                records = json.load(file)

            if not isinstance(records, list):
                raise RuntimeError("JSON database must contain an array")

        if args.q:
            query_path = Path(args.q)

            if not query_path.is_file():
                raise RuntimeError(f"Query file not found: {args.q}")

            with query_path.open("r", encoding="utf-8") as file:
                queries = json.load(file)

            if not isinstance(queries, (dict, list)):
                raise RuntimeError("Query JSON must be an object or an array")

            responses = run_queries(records, queries)

            response_folder = Path(args.r) if args.r else Path(".")
            if not response_folder.is_dir():
                raise RuntimeError("Response folder does not exist")

            timestamp = datetime.now().strftime("%Y%m%d_%H%M")
            response_name = (
                f"response_{STUDENT_ID}_{FIRST_NAME}_{LAST_NAME}_" f"{timestamp}.json"
            )

            response_path = response_folder / response_name

            with response_path.open("w", encoding="utf-8") as file:
                json.dump(responses, file, indent=2)

        return 0

    except (OSError, json.JSONDecodeError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    finally:
        if handler is not None:
            logger.removeHandler(handler)
            handler.close()


if __name__ == "__main__":
    sys.exit(main())
