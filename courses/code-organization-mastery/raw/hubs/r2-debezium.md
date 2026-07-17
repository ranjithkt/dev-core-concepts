---
concept: Connector
source: Debezium (debezium/debezium)
url: https://github.com/debezium/debezium
hub_or_docs: github
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Debezium (debezium/debezium)

**Concepts:** Connector

**Evidence:** CDC platform; source connectors (Postgres, MySQL, Mongo) deployed to Kafka Connect runtime.

**Extract:**

> The PostgreSQL connector is designed to work with Kafka Connect and to be deployed to a Kafka Connect runtime service. The deployed connector will monitor one or more schemas within a database server and write all change events to Kafka topics. Leading CDC platform with connectors for MySQL, PostgreSQL, MongoDB, Oracle, SQL Server, Db2, Cassandra, Vitess, Spanner.
