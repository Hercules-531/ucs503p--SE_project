# Entry 2 · Versioned data routes and error handling

## Project context

The scheme list, scheme detail and PIN lookup use a shared response contract. Missing or invalid keys receive HTTP 401. In a Redis configuration, per-key quotas and the catalogue cache serve separate purposes.

## Project evidence

[code/app/api_contracts.py](https://github.com/Hercules-531/ucs503p--SE_project/blob/master/code/app/api_contracts.py) · [code/tests/test_routes.py](https://github.com/Hercules-531/ucs503p--SE_project/blob/master/code/tests/test_routes.py) · [code/tests/test_rate_limit.py](https://github.com/Hercules-531/ucs503p--SE_project/blob/master/code/tests/test_rate_limit.py)

## Assigned work and checks

This assignment covers the canonical response models and the scheme and PIN routes. A successful request shows data and metadata. Missing or invalid authorization produces the standard error response. The contract tests establish these expectations.
