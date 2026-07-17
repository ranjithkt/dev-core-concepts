---
concept: Validator
source: FluentValidation (FluentValidation/FluentValidation)
url: https://github.com/FluentValidation/FluentValidation
hub_or_docs: github
captured_at: 2026-07-17T16:41:00-04:00
captured_by: research-r2
---

# FluentValidation (FluentValidation/FluentValidation)

**Concepts:** Validator

**Evidence:** .NET validation via fluent interface; AbstractValidator<T> + RuleFor(...).

**Extract:**

> A validation library for .NET that uses a fluent interface and lambda expressions for building strongly-typed validation rules. e.g. public class CustomerValidator: AbstractValidator<Customer> { RuleFor(x => x.Surname).NotEmpty(); }. ValidationResult results = validator.Validate(customer).
