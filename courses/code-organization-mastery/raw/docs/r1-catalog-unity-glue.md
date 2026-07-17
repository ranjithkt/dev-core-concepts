---
concept: Catalog
source: Databricks Unity Catalog + AWS Glue Data Catalog (Databricks/AWS docs)
url: https://docs.databricks.com/aws/en/query-federation/catalog-federation
hub_or_docs: docs
captured_at: 2026-07-17T16:35:00-04:00
captured_by: research-r1
---

Extract (relevant sections):

Databricks Unity Catalog: "you create a connection from your Databricks workspace to your
external catalog, and Unity Catalog crawls the external catalog to populate a foreign
catalog ... that enables your organization to work with your external catalog tables in
Unity Catalog, providing centralized access controls, lineage, search, and more." "When you
query foreign tables in a federated external catalog, Unity Catalog provides the governance
layer, performing functions such as access control checks and auditing."
"A foreign catalog is a securable object in Unity Catalog that mirrors a database or catalog
in an external data system."

AWS Glue Data Catalog: "the catalog federation capability, enabling direct access to Apache
Iceberg tables ... you can discover and query Unity Catalog data ... while maintaining
granular access controls." Supported external catalogs: Hive metastore, AWS Glue, Snowflake.

Evidence for "Catalog": a centralized index of data assets + their metadata (schemas,
lineage, ownership, access policies) that powers discovery, governance, and search — as
opposed to holding the data itself. Cousins: AWS Glue Data Catalog, Apache Atlas, Hive
metastore, service/product catalog. Distinguish from "Registry" (artifact index for
publish/pull) — a Catalog emphasizes discovery/governance/metadata over an asset population.
