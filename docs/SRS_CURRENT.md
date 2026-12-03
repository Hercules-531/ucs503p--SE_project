# BharatOS current software requirements

This supplement describes the application available for local evaluation. The course SRS remains the requirements baseline. Each row below names a behavior that can be demonstrated or verified in the current project.

## Scope and users

Citizens browse scheme information and postal snapshots without an account. Developers create an account and call the versioned API with a key. Administrators inspect operational records and can trigger source-page checks. Operators manage verified input files, migrations and backups. The application provides discovery guidance and provenance. Official providers remain responsible for programme rules and availability.

## Functional requirements

| ID | The system shall | Acceptance evidence |
| --- | --- | --- |
| CS-01 | Let citizens search and combine category, state and audience filters, with an option to include records whose filter information is unspecified. | `tests/test_routes.py`, catalogue pagination and uncertain-filter cases |
| CS-02 | Show scheme details, relevance guidance, source links and available verification dates. | `tests/test_routes.py::test_scheme_detail_displays_summary_relevance_and_source` |
| CS-03 | Compare two distinct schemes, including benefits, eligibility guidance, geographic scope and provenance. | `tests/test_demo.py`, comparison cases |
| CS-04 | Validate six-digit PIN input and display stored postal office records with provenance. | `tests/test_routes.py::test_pincode_api_validates_shape_and_prototype_coverage` |
| CS-05 | Register and authenticate developers, and let them issue, rotate and revoke their own API keys. | `tests/test_developer_access.py`, lifecycle and ownership cases |
| CS-06 | Require an API key on versioned data routes and return consistent success and error envelopes. | `tests/test_routes.py`, API key and envelope cases |
| CS-07 | Apply per-key quotas with configured Redis and reuse cached catalogue data when valid. | `tests/test_rate_limit.py`, `tests/test_cache.py` and `tests/test_service_integration.py` |
| CS-08 | Present an interactive API playground, a local OpenAPI reference and recorded request usage. | `tests/test_browser_workflows.py`, developer and API reference cases |
| CS-09 | Validate source snapshots, normalize records, merge duplicate office entries and retain source metadata. | `tests/test_ogd_pincode.py` and `tests/test_ingestion.py` |
| CS-10 | Show dataset freshness, ingestion runs and API activity through an administrator-protected view. | `tests/test_admin.py` and `tests/test_source_checks.py` |
| CS-11 | Provide a walkthrough with examples available in the running catalogue. | `tests/test_demo.py`, walkthrough cases |
| CS-12 | Back up and restore the PostgreSQL application database and verify the recovered system. | `tests/test_database_backup.py` and `tests/test_compose_deployment.py` |

## Interfaces and constraints

The public portal is server-rendered using FastAPI and Jinja. PostgreSQL serves the Compose deployment and SQLite serves the standalone launcher. Alembic controls schema changes. Redis supplies the optional catalogue cache and quota enforcement. The three data endpoints under `/api/v1` cover the scheme list, a scheme detail and a PIN lookup. The OpenAPI document describes security headers, parameters and response formats.

Developer sessions and API keys are stored as hashes. Standard access logs omit query values, credentials and request bodies. Successful database backups contain account and usage information and require private storage. The responsive portal includes a keyboard-operated mobile menu and supports the system reduced-motion preference.

The local datasets consist of dated scheme snapshots and selected postal data. The historical Department of Posts file provides an archive of 19,252 distinct PINs in the separately imported configuration. A current monthly import, a volunteer usability study and production deployment remain outside the verified local delivery. [Data source register](DATA_SOURCES.md) · [Evaluation evidence](evaluation/README.md)

## Development and testing method

BharatOS used incremental development to deliver independently testable capabilities.
Iterative improvements then refined the search interface, API and import diagnostics.
The requirements-to-test links apply the V-model idea of matching specification and
verification without requiring the project to follow the V-model as a whole.

Unit and route tests verify validation, error contracts and filtering. Browser tests
exercise full public and developer workflows. PostgreSQL, Redis and Compose tests cover
integration, including database recovery. The test matrix identifies reproducible evidence
for each required behavior. [Requirements and tests](REQUIREMENTS_TESTS.md)
