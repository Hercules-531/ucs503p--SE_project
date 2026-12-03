# Entry 3 · Key lifecycle and demo walkthrough

## Project context

A local developer can create a key, run a protected request, inspect the response and revoke the key. Repeating the same request with the revoked key demonstrates the authentication boundary.

## Project evidence

[code/tests/test_browser_workflows.py](https://github.com/Hercules-531/ucs503p--SE_project/blob/master/code/tests/test_browser_workflows.py) · [docs/LAB_GUIDE.md](https://github.com/Hercules-531/ucs503p--SE_project/blob/master/docs/LAB_GUIDE.md)

## Assigned work and checks

This assignment connects the developer console to the protected request path. For the demonstration, issue a key, inspect the successful response, revoke the key and repeat the same request. The browser integration test checks those transitions.
