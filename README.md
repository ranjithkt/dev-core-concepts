# 🧠 dev-core-concepts

A home for **deeply-taught software engineering courses** — the kind that don't just list concepts, but teach you *how to think* so you can reach for the right one at the right time.

> This repository is designed to hold **multiple courses** over time. Each course lives in its own folder under `courses/` and is fully self-contained (its own README, lessons, research archive, and assets).

## 📚 Courses

| Course | Folder | What it teaches |
|--------|--------|-----------------|
| **Code Organization Mastery** | [`courses/code-organization-mastery/`](courses/code-organization-mastery/README.md) | A repeatable method for going from *requirements → layers → classes/design patterns → structural "lingo" concepts (Engine, Pipeline, …)*, plus a comprehensive catalog of design patterns, OO principles, and role concepts — and how to **combine** them. |

## 🗂️ Repository conventions

Every course under `courses/<course-slug>/` follows the same shape so they're easy to navigate:

- `README.md` — the course home page: the promise, the syllabus, and the recommended learning path.
- Numbered part-folders (e.g. `part-a-*`, `part-b-*`) containing numbered `*.md` lessons.
- `00-start-here/` — orientation, the mental model, the method overview, and the master index/glossary.
- `raw/` — the **research provenance archive**: raw source extracts and a consolidated concept inventory that back the course's claims. Nothing in `raw/` is required reading; it exists so the curation is auditable.
- `assets/` — images/diagrams referenced by lessons.

### Lesson conventions

- Each lesson is a standalone Markdown file with YAML front matter and prev/next navigation links.
- Code examples are in **C#** and/or **Rust**, chosen per concept for whichever illustrates it best.
- Cross-references are relative Markdown links, so they work both on GitHub and in a local editor.

## 🚀 Getting started

Open the course README and follow the learning path:

➡️ **[Code Organization Mastery →](courses/code-organization-mastery/README.md)**
