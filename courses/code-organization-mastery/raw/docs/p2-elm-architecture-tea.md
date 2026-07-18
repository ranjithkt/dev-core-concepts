# Extract — The Elm Architecture (TEA / Model-View-Update)

Source URL: https://guide.elm-lang.org/architecture/
Captured: 2026-07-17 (ET) via WebFetch. Real source.

## Core
A pattern for architecting interactive programs (web apps, games). Every Elm program breaks into
three parts:
- **Model** — the state of your application.
- **View** — a way to turn state into HTML.
- **Update** — a way to update state based on **messages**.

The runtime renders the Model as HTML; the environment sends **messages** ("they clicked a button")
back into **Update**, which produces a new Model. Strictly **unidirectional** data flow.

## Why captured
- Canonical source for the **Model-View-Update (MVU)** architectural style (a-05) — the reactive,
  unidirectional-dataflow cousin of MVC/MVVM/MVP (v1 a-02 #mvc-mvvm-mvp), for the Presentation
  floor.
- Note it explicitly: "projects like **Redux** have been inspired by The Elm Architecture" — so MVU
  is the conceptual root of the Redux/Flux unidirectional-store pattern widely used in front ends.
