# Entry 2 · Validation, normalization and repeatable import

## Project context

The PIN adapter groups multiple office records under a single PIN and combines duplicate entries. A rejected batch leaves existing data available. The approved-file scheduler verifies a pinned digest.

## Project evidence

[code/app/scheduled_import.py](https://github.com/Hercules-531/ucs503p--SE_project/blob/master/code/app/scheduled_import.py) · [code/tests/test_ogd_pincode.py](https://github.com/Hercules-531/ucs503p--SE_project/blob/master/code/tests/test_ogd_pincode.py) · [code/tests/test_ingestion.py](https://github.com/Hercules-531/ucs503p--SE_project/blob/master/code/tests/test_ingestion.py)

## Assigned work and checks

The ingestion work covers adapter parsing, normalization and reliable repeat imports. Test fixtures show how repeated office rows combine and how a rejected batch preserves existing records. The scheduler checks a supplied digest before performing an approved import.
