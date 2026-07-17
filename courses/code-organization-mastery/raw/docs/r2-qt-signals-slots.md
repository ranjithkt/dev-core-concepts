---
concept: Signal, Emitter, Observer-role
source: Qt Signals & Slots (doc.qt.io)
url: https://doc.qt.io/qt-6/signalsandslots.html
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Qt Signals & Slots (doc.qt.io)

**Concepts:** Signal, Emitter, Observer-role

**Evidence:** A signal is emitted when an event occurs; connected slots are called; loosely coupled + type-safe.

**Extract:**

> A signal is emitted when a particular event occurs. A slot is a function that is called in response to a particular signal. The signals and slots mechanism is type safe. Signals and slots are loosely coupled: A class which emits a signal neither knows nor cares which slots receive the signal. Only classes that inherit from QObject can contain signals and slots.
