# Architecture Decision Records

Assignment Avengers — Windsor Tuxedo AI-Assisted Scheduling System

This document summarizes the six accepted decisions from the MSSE692 Week 3 architecture and Week 4 detailed design documents and their implementation consequences at MSSE696 closeout.

## ADR-001: Lightweight Modular Monolith

**Status:** Accepted and implemented.

**Context:** A small rental business requires a maintainable scheduling application without unnecessary distributed infrastructure.

**Decision:** Separate routes, services, models, configuration and external gateways within one Flask application rather than independently deployed microservices.

**Consequences:** Simplifies development and testing; independent service scaling is limited.

## ADR-002: Outlook Calendar as the Scheduling System of Record

**Status:** Accepted and implemented.

**Context:** Staff need a shared calendar without conflicting appointment records across multiple systems.

**Decision:** Use Microsoft Outlook Calendar through Microsoft Graph as the authoritative scheduling calendar.

**Consequences:** Reduces duplication and synchronization complexity, but introduces dependence on Graph availability, permissions and response times. Atomic conflict prevention remains unresolved.

## ADR-003: Structured Natural-Language Intent

**Status:** Accepted; optional adapter implemented.

**Context:** Natural-language interaction may simplify scheduling, but probabilistic AI output must not control booking correctness.

**Decision:** Use OpenAI for optional structured intent interpretation, not autonomous calendar control. Deterministic application services retain booking authority; conventional booking remains available.

**Consequences:** Limits AI authority. AI accuracy, cost and usability benefits require further evaluation. SDK initialization alone does not verify live model behavior.

## ADR-004: Python and Flask Application Layer

**Status:** Accepted and implemented.

**Context:** The project requires a lightweight web application with straightforward API development and automated testing.

**Decision:** Use Python, Flask, Marshmallow validation and dependency-injected gateway implementations.

**Consequences:** Supports modular testing and a small deployment footprint. Dependency maintenance and production hosting remain operational responsibilities.

## ADR-005: Single Managed Web Application

**Status:** Accepted; production deployment not validated.

**Context:** A small business does not require a complex distributed deployment architecture for its initial application.

**Decision:** Target a single managed web application instead of independently deployed services.

**Consequences:** Reduces infrastructure complexity. Production WSGI, TLS, secure configuration and operational monitoring still require implementation or verification.

## ADR-006: Outlook Calendar for Persistent Scheduling Data

**Status:** Accepted and implemented for scheduling records.

**Context:** Maintaining both a relational appointment database and Outlook would duplicate scheduling data and require synchronization.

**Decision:** Store persistent appointment records in Outlook event fields and metadata. Retain business configuration in the application configuration store rather than maintaining a second appointment database.

**Consequences:** Eliminates duplicate appointment persistence. Graph failures, ambiguous writes and concurrency require additional coordination and recovery mechanisms. Process-local idempotency and rate-limit state are not durable.
