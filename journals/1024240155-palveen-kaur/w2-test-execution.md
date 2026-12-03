# Entry 2 · Test levels and regression checks

## Project context

The suite includes unit, route, browser and service tests. Useful negative cases include invalid PIN input, missing keys, invalid comparison selections and a rejected input batch.

## Project evidence

[code/tests/test_routes.py](https://github.com/Hercules-531/ucs503p--SE_project/blob/master/code/tests/test_routes.py) · [code/tests/test_demo.py](https://github.com/Hercules-531/ucs503p--SE_project/blob/master/code/tests/test_demo.py) · [code/tests/test_browser_workflows.py](https://github.com/Hercules-531/ucs503p--SE_project/blob/master/code/tests/test_browser_workflows.py)

## Assigned work and checks

The testing assignment covers positive and negative cases at unit, route and browser levels. Representative checks include a six-digit PIN, two valid scheme choices, authorization with an issued key and rejection when the key is invalid or revoked.
