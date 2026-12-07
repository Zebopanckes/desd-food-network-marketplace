# DESD Food Network Marketplace

UFCFTR-30-3 Distributed and Enterprise Software Development - Group 24 (Task 1).

Case study: Bristol Regional Food Network digital marketplace.

## Team and roles

Roles are flexible and reviewed each sprint.

| Member            | Role                      |
| ----------------- | ------------------------- |
| Alec Brothwood    | Coordinator               |
| Ashley Shoniwa    | Modelling lead            |
| Okan Kaynak       | Automation lead           |
| Bartek Markiewicz | Analysis and quality lead |

## Project management

- Jira board: https://desd-group24.atlassian.net/jira/software/projects/SCRUM
- Sprint 0: group setup. Sprint 1: strategic process analysis and project setup. Sprint 2: socio-technical and operational modelling with initial automation. Sprint 3: final implementation, integration and demo.

## Repository structure

| Folder          | Contents                                                                                       |
| --------------- | ---------------------------------------------------------------------------------------------- |
| docs/           | Analysis notes, stakeholder analysis, LESP notes, meeting minutes, project management evidence |
| i-star/         | i* Strategic Dependency and Strategic Rationale models                                         |
| bpmn-strategic/ | Strategic-level BPMN model of the enterprise                                                   |
| camunda/        | Executable Camunda operational BPMNs for both functionalities, Forms and run instructions      |
| services/       | Service-task code and mock or sandbox external services                                        |
| traceability/   | Traceability from stakeholder goals to BPMN to Camunda                                         |

## How to run

See the [Camunda model and form instructions](camunda/README.md) for importing
the checkout/payment BPMNs and forms into Camunda.

## Commit convention

Include the Jira key in commit messages, for example: SCRUM-13: add strategic BPMN draft.
