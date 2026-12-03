# BharatOS data flow diagrams

The rectangles represent external entities. Rounded rectangles are processes. The open-ended rectangles represent logical stores. Arrows name data in transit. Where two arrows share a label, the process reads and writes records of that type. These diagrams show data movement. The activity and sequence diagrams explain execution order and failure branches.

## Context diagram

![Context DFD for BharatOS](dfd-context.svg)

The system exchanges scheme, comparison and postal results with citizens, developer access and data with developers, and monitoring results with administrators. The official source entity represents the provider of published snapshots and of responses to source-page checks. An operator can obtain a snapshot and provide it to the importer.

## Level 1

![Level 1 DFD for BharatOS](dfd-level-1.svg)

| Process | Data handled |
| --- | --- |
| 1.0 Public discovery | Receives filters and identifiers. Reads catalogue and provenance to serve search, details, comparison and PIN lookup. |
| 2.0 Developer access and API | Receives credentials, key actions and requests. Reads or updates developer records, retrieves normalized data, uses Redis when configured, and records API activity for usage reporting. |
| 3.0 Import and normalization | Reads approved snapshots, validates and groups records, stores normalized data and provenance, and records the run and checkpoint. |
| 4.0 Monitoring | Accepts administrator requests. Reads data and operational results, runs fixed source-page checks when requested or scheduled, and stores their observations. |

D1 is the normalized civic catalogue and its provenance. D2 holds developer accounts, sessions and key records. D3 contains request logs, ingestion runs and source checks. D4 contains optional Redis records and counters. Every external flow in the context diagram has a corresponding flow in Level 1.
