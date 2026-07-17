---
concept: Ledger
source: TigerBeetle (docs.tigerbeetle.com) + Amazon QLDB (AWS docs)
url: https://docs.tigerbeetle.com/concepts/debit-credit/
hub_or_docs: docs
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

TigerBeetle: "TigerBeetle is a reliable, fast, and highly available database for financial
accounting. It tracks financial transactions or anything else that can be expressed as
double-entry bookkeeping." "Another critical element of Debit/Credit systems is
immutability: once transfers are recorded, they cannot be erased. Reversals are implemented
with separate transfers to provide a full and auditable log of business events. ...
TigerBeetle enforces append-only immutability."
"each asset or type of value in TigerBeetle is tracked on a separate ledger. The ledger
field indicates what is being transferred."

Amazon QLDB: "In Amazon QLDB, the journal is the core of the database. Structurally similar
to a transaction log, the journal is an immutable, append-only data structure ... QLDB uses
the journal to determine the current state of your ledger data by materializing it into
queryable, user-defined tables. ... blocks are sequenced and hash-chained to guarantee data
integrity."

Evidence for "Ledger": an append-only, immutable, auditable record of value-changing events
(often double-entry: every debit has a matching credit); current balances are a
materialization of the transfer history. Pattern-DNA: event sourcing + append-only log.
Note tie to "Journal" (QLDB's ledger is built on a journal). Cousins: Hyperledger,
Modern Treasury Ledgers, double-entry-on-Postgres.
