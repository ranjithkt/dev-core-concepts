# Extract — The C4 model for visualising software architecture

Source URL: https://c4model.com/
Captured: 2026-07-17 (ET) via WebFetch. Real source. Author: Simon Brown.

## Core
A developer-friendly approach to software-architecture diagramming built on **hierarchical
abstractions** and **hierarchical diagrams**:
1. Abstractions: **software system → container → component → code**.
2. Core diagrams: **System Context → Container → Component → Code**.
3. Supporting diagrams: **System Landscape, Dynamic, Deployment**.
4. Notation-independent and tooling-independent.

## Why captured
- Provenance for the **decision-framing / architecture-views** entry (a-08) alongside the 4+1 view
  model — how to *document/communicate* an architecture at multiple zoom levels.
- The C4 **"Container"** abstraction (a separately deployable/runnable unit — an app, service,
  database, SPA) is the vocabulary that anchors **deployment topologies** (a-07): tiers, monolith
  vs modular monolith vs microservices are all statements about how many containers exist and how
  they map to systems. Note: C4 "container" ≠ OS/OCI container (d-05 #container disambiguation).
