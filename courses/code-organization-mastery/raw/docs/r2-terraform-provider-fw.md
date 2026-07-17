---
concept: Provider
source: Terraform Plugin Framework — Providers (HashiCorp)
url: https://developer.hashicorp.com/terraform/plugin/framework/providers
hub_or_docs: docs
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# Terraform Plugin Framework — Providers (HashiCorp)

**Concepts:** Provider

**Evidence:** Providers are Terraform plugins defining resources/data sources; Schema + Configure methods.

**Extract:**

> Providers are Terraform plugins that define resources and data sources for practitioners to use. Providers are wrapped by a provider server for interacting with Terraform. The provider.Provider interface Schema method defines a schema describing what data is available in the provider's configuration. The Configure method handles configuration of provider-level data or clients (credentials, endpoints).
