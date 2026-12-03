# Software engineering viva

Start with a real BharatOS task: a citizen looks for a scheme, a developer requests a normalized record, or an administrator investigates an unsuccessful import. Explain what the user expects, what the system does, and how a test verifies the result.

## Software development life cycle

An SDLC organizes requirements, design, implementation, testing, delivery and maintenance. A life-cycle model describes how the team orders and revisits those activities.

| Model | How it works | When to choose it |
| --- | --- | --- |
| Waterfall | Complete and review each major activity before the next begins. Late changes usually require revisiting earlier work. | A project with stable requirements and controlled formal sign-offs. |
| V-model | Pair each specification or design level with a corresponding test level. Requirements inform acceptance tests, and component design informs component tests. | A project that needs explicit test traceability and verification at several levels. |
| Iterative | Revisit a working solution to improve it after feedback. | A project that can learn from repeated demonstrations and evaluation. |
| Incremental | Deliver usable capabilities in successive additions. Each addition expands the working system. | A project whose capabilities can be implemented and validated separately. |
| Spiral | Repeat planning, risk analysis, engineering and evaluation, emphasizing the highest risks each time. | A project with substantial uncertainty that warrants explicit risk reviews. |
| Agile | Work in short cycles, deliver frequently and adapt priorities using feedback. | A project with changing priorities and a stakeholder who can review working builds. |

**Why was incremental development appropriate for BharatOS?** The team could verify public discovery and the API contract early. Database storage, developer access, ingestion and monitoring added distinct capabilities. Feedback could still change an existing interface, which is iterative work. The life-cycle choice did not require claiming that the team practiced a specific Agile framework.

## Software Requirements Specification

An SRS records the expected behavior, quality constraints, interfaces and acceptance conditions. A functional requirement describes what the system does. A nonfunctional requirement constrains how it operates. For example, returning a scheme and its source is functional. Keeping credentials out of logs is a security constraint.

A useful requirement is unambiguous and testable. “The API shall be secure” is too broad. “A request to the protected scheme list with an invalid key shall return HTTP 401 with an error code and request identifier” gives a tester a concrete input and expected output. Traceability connects the requirement ID to its test and makes changes easier to review. [Current SRS](SRS_CURRENT.md) · [Test coverage](REQUIREMENTS_TESTS.md)

## UML and data flow diagrams

| View | Question it answers in BharatOS |
| --- | --- |
| Use case | Who interacts with BharatOS and what goals do they have? |
| Class | What concepts exist and how do records, datasets and keys relate? |
| Sequence | In which order do key validation, quota checks, data retrieval and logging happen for a request? |
| Activity | Which decisions and branches occur during snapshot validation and import? |
| Component | Which application components depend on PostgreSQL, Redis and source adapters? |
| DFD | What data crosses the system boundary and where is it transformed or stored? |

**What does it mean to balance a DFD?** Every data flow crossing the context boundary appears at the next level. The Level 1 diagram can add internal flows and stores. It cannot silently change what external participants send or receive.

**How is a DFD different from an activity diagram?** A DFD labels the data moving between processes, entities and stores. An activity diagram shows control flow, including branches and order. For example, a DFD shows a snapshot moving to the importer and normalized records moving to storage. The activity diagram shows what happens when validation fails. [DFD levels and legend](diagrams/DFD.md) · [UML sources](diagrams/README.md)

## Software testing

**Verification and validation.** Verification checks implementation against the specification. Validation checks whether the result solves a user's problem. An automated test that checks an invalid key returns 401 is verification. Observing a volunteer complete a first API call would support validation. The volunteer pilot has a protocol and remains open.

**Levels.** Unit tests exercise isolated data and validation logic. Integration tests exercise boundaries such as PostgreSQL and Redis. System tests exercise a complete workflow through the browser or API. Acceptance tests check the criteria a user or evaluator uses to judge the result.

**Techniques.** Black-box testing selects inputs and observes outputs. White-box testing uses knowledge of implementation paths. Equivalence partitioning groups inputs expected to behave alike. Boundary-value analysis checks edges, such as five, six and seven digits for PIN input. Regression testing repeats existing checks after a change. A smoke test quickly establishes that a running build can serve a few critical workflows.

**What is a test case?** State the requirement, preconditions, input or steps, and expected result. Record the actual result only after executing the case. For the key lifecycle, create a key, verify a protected request succeeds, revoke the key and rerun the same request. The acceptance checks are HTTP 200 before revocation and HTTP 401 afterward.

**What is the difference between a fixture and a verified source?** A fixture supplies controlled input for repeatable tests. Official source provenance requires separate verification. Passing a CSV parser test with a fixture does not establish that a current government file was obtained.

For a short team rehearsal, everyone should be able to trace one citizen task and one protected API request from the interface to storage, explain one UML diagram and one DFD arrow, and name a requirement with its corresponding test.

Further reading: [SEBoK life-cycle models](https://sebokwiki.org/wiki/Life_Cycle_Models), [OMG UML specification](https://www.omg.org/spec/UML/) and [ISTQB Foundation Level testing syllabus](https://www.istqb.org/certifications/certified-tester-foundation-level).
