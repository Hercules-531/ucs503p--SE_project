# Entry 1 · Developer accounts and API keys

## Project context

The developer workflow registers an account, creates a session at sign-in and issues a personal API key. Stored key hashes and ownership checks support rotation and revocation without exposing the raw key later.

## Project evidence

[code/app/main.py](https://github.com/Hercules-531/ucs503p--SE_project/blob/master/code/app/main.py) · [code/app/credentials.py](https://github.com/Hercules-531/ucs503p--SE_project/blob/master/code/app/credentials.py) · [code/tests/test_developer_access.py](https://github.com/Hercules-531/ucs503p--SE_project/blob/master/code/tests/test_developer_access.py)

## Assigned work and checks

This assignment covers the developer account, the authenticated session and ownership of a personal key. The corresponding lifecycle tests exercise account creation, key issue, rotation and revocation. The console provides the same sequence for demonstration.
