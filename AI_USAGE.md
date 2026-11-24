# AI Usage Disclosure



## Tools used

Google Gemini.

## Conversation links

https://share.gemini.google/3pqqY7hVbm0G

## What I used them for

i used it almost for everything but mainly for:
Understanding autograder edge cases, generating strict regex validations for CSV data, writing the database query and filtering logic, and structuring the `argparse` CLI and logging setup.

## Which parts of the code were AI-generated or substantially AI-assisted

- `validator.py`: `validate_row()` (AI-generated)
  - `query.py`: `run_query()` and `run_queries()` (AI-generated)
  - `flight_parser.py`: `main()` (Substantially AI-assisted CLI routing and try/except structure)
  - `csv_loader.py`: `parse_files()` and `to_record()` (AI provided the logical blueprint and step-by-step logic)
## Key prompts
1. "Explain the validate_row() function in validator.py line by line."
  2. "explain what I need to implement in to_record() function. Do not rewrite the entire code.explain the purpose of each function, the Python concepts required, and the implementation steps."
  3. "How should I structure the three input modes: single CSV file (-i), directory of CSV files (-d), and JSON database (-j)?"


## What I changed or verified myself
 I implemented the final query response file generation, integrated the `csv_loader.py` functions together into a working loop, and manually tested the application to ensure the logger cleanly closed without duplicating lines between runs.
