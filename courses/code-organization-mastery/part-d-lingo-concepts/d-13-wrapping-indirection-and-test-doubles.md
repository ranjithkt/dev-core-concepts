---
title: "Wrapping, Indirection & Test Doubles"
course: "Code Organization Mastery"
part: "D · Lingo Concepts"
lesson: "d-13"
summary: "Role names for things that stand in front of or in place of another object — wrappers, shims, proxies, and the five test doubles (dummy, stub, spy, mock, fake)."
---

[← Prev: Guarding, Access-Control & Policy](d-12-guarding-access-control-and-policy.md) · **D · Lingo Concepts → Wrapping, Indirection & Test Doubles** · [Next: Observation, Metrics & Reporting →](d-14-observation-metrics-and-reporting.md)

# 🎁 Wrapping, Indirection & Test Doubles

If Part D is a city of specialists, this district is full of **body doubles and storefronts** — roles that stand *in front of* something (a thin skin over a shop window) or *in place of* it (a stunt double who takes the fall so the star doesn't have to). None of them are the real thing; that's the entire point. Some wrap a real object to adjust its surface (Wrapper, Shim, Decorator, Skin), some are stand-ins for identity or remoteness (Surrogate, Sidecar, Ambassador), and some are the stunt doubles we hire only for tests (Stub, Mock, Fake, Spy, Dummy). Get the vocabulary right and code reviews stop arguing about whether "that thing is a mock or a stub."

### Disambiguation — the five test doubles (Meszaros / Fowler)

Everyone says "mock" for all of them; the five are distinct *by intent*, not by shape. Pick the **least powerful** one that proves your point.

| Double | Stands in by… | Real logic? | Asserts calls? | Canonical use |
| --- | --- | --- | --- | --- |
| **Dummy** | filling a slot, never used | no | no | satisfy a required parameter |
| **Stub** | returning canned answers | no (scripted) | no | feed indirect inputs to the SUT |
| **Spy** | recording how it was called | no (scripted) | after the fact | assert "this call happened" |
| **Mock** | pre-set expectations | no (scripted) | yes, up front | verify an interaction protocol |
| **Fake** | a lightweight working impl | yes (shortcut) | no | swap a real DB/service in tests |

And the wrappers people conflate:

- **Wrapper** — the umbrella: encloses X to *adjust its surface* (add, adapt, hide, or guard).
- **Shim** — a *compatibility* wrapper: bridges an API/version gap; deliberately adds no new behavior.
- **Surrogate** — a *stand-in identity*: an object/key you hold and talk to as if it were the real subject (Proxy family).

## Wrapper
🎯 **Enclose a thing to adjust its surface.** The umbrella role — any thin layer that wraps another object to add, adapt, hide, or guard; you reach for the *specific* name once you know **why** you're wrapping. **DNA:** the whole Decorator/Adapter/Facade/Proxy family. *Looks like:* `BufferedX`, `XWrapper`, a boxed `Integer`. **Keep it honest:** a wrapper that grows its own domain logic is no longer a wrapper — it's a component wearing a disguise. **See:** [Adapter-role](d-02-boundaries-and-access.md#adapter-role) · [Decorator](#decorator) · [Facade-service](d-02-boundaries-and-access.md#facade-service) · [Proxy](d-02-boundaries-and-access.md#proxy).

## Shim
🎯 **A thin compatibility layer bridging two APIs or versions.** Reach for it when new code must speak an old contract (or old callers a new one) without either side changing. **DNA:** Adapter, kept deliberately behavior-free. *Looks like:* `es5-shim`, a browser polyfill, a version-bridging `CompatX`. **Keep it honest:** a shim that starts *translating meaning* has become an Adapter or Mapper — rename it.

## Stub
🎯 **A canned responder standing in for a real collaborator.** Feeds the system-under-test pre-scripted indirect inputs so one path can be exercised; it answers only what you programmed and nothing else. **DNA:** Test Double (supports state verification). *Looks like:* `when(repo.find(id)).thenReturn(user)`. **Keep it honest:** a stub that also asserts *how* it was called has crossed into Mock/Spy territory — see the opener table.

## Mock
🎯 **A double pre-loaded with expectations that assert *how* it was called.** Reach for it when the contract under test is an *interaction* ("did we charge the gateway exactly once?"), not a return value; the verification *is* the test. **DNA:** Test Double (behavior verification). *Looks like:* Mockito `verify()`, `unittest.mock`, Moq `.Verify()` — note a Moq `Mock<T>` is only truly a *mock* once you `.Verify()`, otherwise it's a stub. **Keep it honest:** over-mocking freezes tests to implementation detail — mock roles and protocols, not every internal call.

## Fake
🎯 **A working, lightweight substitute implementation.** Use it when a stub would need a mountain of canned answers — a fake has real behavior but takes a production-unsafe shortcut (in-memory, no durability). **DNA:** Test Double (supports state verification). *Looks like:* an in-memory `FakeUserRepository`, SQLite-for-tests, a `MemoryStream`. **Keep it honest:** a fake that drifts from the real thing's semantics yields false-green tests — contract-test it against the real impl.

**Stub vs Mock vs Fake — one seam, three doubles (C#):**

```csharp
// SUT (CheckoutService) depends on IPaymentGateway. Same seam, three doubles:

// STUB — scripted answer, NO assertion on how it's used (an indirect input).
var stub = new Mock<IPaymentGateway>();
stub.Setup(g => g.Charge(100m)).Returns(PaymentResult.Ok);

// MOCK — same setup, but the assertion IS the test (behavior verification).
var mock = new Mock<IPaymentGateway>();
mock.Setup(g => g.Charge(100m)).Returns(PaymentResult.Ok);
mock.Verify(g => g.Charge(100m), Times.Once);   // fails if the call never happened

// FAKE — a genuine in-memory implementation, no scripting at all.
sealed class InMemoryGateway : IPaymentGateway {
    public readonly List<decimal> Charged = new();
    public PaymentResult Charge(decimal amt) { Charged.Add(amt); return PaymentResult.Ok; }
}
```

## Spy
🎯 **A stub that also records how it was called.** Reach for it when you want a canned response *and* the ability to assert calls *afterward*, rather than declaring expectations up front (unlike a mock). **DNA:** Test Double (stub + recording). *Looks like:* Sinon `spy()`, Jasmine spies, a hand-rolled `CallLog`. **Keep it honest:** a spy *observes* — script rich return logic and it's a fake; assert up front and it's a mock.

## Dummy
🎯 **A placeholder passed but never actually used.** The simplest double: satisfies a required parameter or constructor arg so the code compiles and runs down the path you care about. **DNA:** Test Double (inert). *Looks like:* `new User()` or a throwaway object handed in only to fill a signature. **Keep it honest:** the moment a dummy's methods actually get called you needed a stub — a dummy that gets *used* is a bug in the test.

## Surrogate
🎯 **A stand-in identity or object representing the real one.** You interact with the surrogate as though it were the subject; it forwards, defers, or simply *is* the handle you hold. **DNA:** Proxy family. *Looks like:* a surrogate key on a DB row, a client-side surrogate object. **Keep it honest:** this is Proxy under another name — don't redefine the machinery, point to its home. **See:** [Proxy](../part-c-design-patterns/c-02-structural.md#proxy).

## Skin
🎯 **A swappable presentation layer over an unchanged core.** Reach for it when the same engine must wear different looks or themes without touching behavior — the skin owns appearance, nothing more. **DNA:** Strategy (over presentation). *Looks like:* editor / media-player skins, a hot-swappable `Theme`/`Skin`. **Keep it honest:** a skin that changes *what the app does* (not just how it looks) is a behavioral Strategy masquerading as a skin.

## Sidecar
🎯 **A helper process deployed alongside a main one, sharing its lifecycle.** Reach for it to add cross-cutting capability (TLS, telemetry, routing) to a service *without* changing its code — the sidecar rides in the same pod/host. **DNA:** Proxy/Ambassador at the process level. *Looks like:* an Istio/Envoy sidecar container. **Note:** the deployment-pattern machinery lives in Part C — framed here only as a role. **See:** [Sidecar](../part-c-design-patterns/c-07-resilience-and-integration.md#sidecar).

## Ambassador
🎯 **An out-of-process proxy handling remote access on a client's behalf.** Reach for it to push retry / routing / auth for a remote dependency into a local helper, so the app talks to `localhost` and the ambassador deals with the network. **DNA:** Proxy (out-of-process); a specialization of Sidecar for outbound calls. *Looks like:* an Envoy ambassador, the Azure Ambassador pattern. **Note:** machinery in Part C. **See:** [Ambassador](../part-c-design-patterns/c-07-resilience-and-integration.md#ambassador).

## Null Object
🎯 **A do-nothing stand-in for "nothing here," so callers never null-check.** Reach for it to replace scattered `if (x != null)` guards with a valid, inert object that satisfies the interface and does nothing (or returns empty). **DNA:** Null Object (a lesser-known GoF variant). *Looks like:* `NullLogger`, `Collections.emptyList()`. **Keep it honest:** silence can swallow a genuinely-missing dependency — reserve it for the *truly optional*. **See:** [Null Object](../part-c-design-patterns/c-08-gof-variants-and-lesser-known.md); a typed cousin that carries domain meaning is the [Special Case](../part-c-design-patterns/c-05-enterprise-patterns.md#special-case).

```csharp
public interface INotifier { void Send(string msg); }

// Callers used to guard:  if (notifier != null) notifier.Send(...)
// The Null Object removes the check by being a valid, inert INotifier:
public sealed class NullNotifier : INotifier {
    public static readonly NullNotifier Instance = new();
    public void Send(string msg) { /* deliberately nothing */ }
}

// Wiring: default to the Null Object instead of null.
INotifier notifier = config.Notifier ?? NullNotifier.Instance;
notifier.Send("done");   // always safe — no null check anywhere
```

## Decorator
🎯 **Wrap an object to add behavior while keeping the exact same interface.** Reach for it to layer optional concerns (buffering, compression, caching) at runtime instead of subclassing every combination. **DNA:** Decorator. *Looks like:* `new BufferedInputStream(new FileInputStream(...))`. **Note:** framed here as a *role*; the full pattern — and how it differs from Proxy (same interface, different intent) and Adapter (different interface) — lives in Part C. **See:** [Decorator](../part-c-design-patterns/c-02-structural.md#decorator).

## 🎁 Takeaways
- Every role here speaks the language of **indirection**: it sits in front of, or in place of, something real — so name it for *why*, not just *that*, it wraps.
- The five test doubles differ by **intent**, not shape: Dummy (unused), Stub (canned input), Spy (records), Mock (asserts interaction), Fake (real-but-light). Reach for the least powerful one that proves the point.
- Wrapper is the umbrella; **Shim** = compatibility, **Surrogate/Proxy** = stand-in identity, **Decorator** = add behavior, **Adapter** = change interface, **Facade** = simplify.
- **Sidecar** and **Ambassador** push wrapping out to a separate *process*; their machinery lives in Part C resilience/integration.
- **Null Object** trades null checks for safe silence — but never let it hide a dependency you actually needed.
- Keep every stand-in honest: a double that grows real logic, a shim that starts translating, or a skin that changes behavior has quietly become something else.

[← Prev: Guarding, Access-Control & Policy](d-12-guarding-access-control-and-policy.md) · **D · Lingo Concepts → Wrapping, Indirection & Test Doubles** · [Next: Observation, Metrics & Reporting →](d-14-observation-metrics-and-reporting.md)
