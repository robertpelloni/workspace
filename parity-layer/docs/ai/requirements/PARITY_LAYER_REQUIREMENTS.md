# Parity Layer — Requirements

> Problem understanding and requirements. Companion to `../design/PARITY_LAYER_ARCHITECTURE.md`.

---

## 1. Problem

We build customer-facing technology across three product lines — a web interface, a web client, a mobile app (delivered as a wrapper over the web client or with native controls), and all resulting branded pages when white-labelled. These products already contain work that equals or exceeds competing products, and some that no competitor has at all.

That creates three distinct business problems:

1. **Capability is invisible.** A prospect comparing us against an incumbent cannot see that we match them, because our interface is arranged differently. The claim "we do everything they do" is unprovable from the product itself.
2. **Innovation and legibility pull against each other.** Every improvement we add makes the default interface denser and further from what a new user already knows how to operate. Doing better makes us look different, and different reads as unfamiliar, not superior.
3. **Interface evolution is unstructured.** Without a way to hold one thing constant and vary another, we cannot tell whether a layout change actually improved anything.

## 2. The outcome we want

A customer-facing presentation layer in which:

- Every surface can render **identical in layout and function** to a named competing product, by default.
- Everything we do better, and everything unique to us, is **preserved in full and hidden by default**.
- A switch reveals the enhanced state, demonstrating on demand that we match **and** exceed.
- Development continues to innovate and add superior functionality in all aspects, including upgraded and updated interfaces — it is never frozen at parity.
- The two states act as a **design lab**: implementing the same elements in multiple ways teaches us which ordering, grouping and emphasis is genuinely most intuitive.
- Layout converges over time on **maximum efficiency**, prioritising the most important and most-used elements, in rational and intuitive order.

---

## 3. Requirements

### R1 — Parity presentation

Every customer-facing surface SHALL be able to render a presentation matching the named reference product in element inventory, order, prominence, and function.

### R2 — Preservation, never deletion

No capability SHALL be removed, stubbed, or unwritten to achieve parity. Capabilities not shown in parity SHALL remain fully built, tested, and reachable via the switch.

### R3 — Default parity

The parity presentation SHALL be the default render for customer-facing surfaces. Enhanced SHALL require explicit selection.

### R4 — Continuous innovation

The enhanced lane SHALL continue to receive new and superior functionality and interface upgrades independently of parity state. Parity SHALL NOT constrain the roadmap.

### R5 — Disposition declaration

Every capability SHALL declare a parity disposition at definition time: `parity-core`, `parity-extended`, `enhanced-only`, or `restricted`. A capability SHALL NOT merge without one.

### R6 — Restricted floor

Safety, consent, legal, age-verification, payment-disclosure, and accessibility affordances SHALL render in every presentation. Parity SHALL NOT be able to suppress them.

### R7 — Safe-equivalents

Where reproducing a reference's behaviour would compromise our own product promises (privacy, safety, consent), we SHALL reproduce the element's slot, purpose and placement while substituting our safe behaviour. This SHALL be recorded explicitly in the element registry.

### R8 — Appearance and function equivalence

Parity SHALL cover layout, structure, ordering, and function. It SHALL NOT reproduce a competitor's visual identity — no logos, icon artwork, typefaces, colour systems, or copy.

### R9 — Multi-variant support

The architecture SHALL support multiple structural variants per surface. Two SHALL ship initially: the reference-shaped variant and our own. Adding further variants SHALL NOT require architectural change.

### R10 — White-label composition

Brand/theming SHALL be an orthogonal axis: any presentation and any variant SHALL render correctly under any tenant's brand tokens. In parity mode under a tenant, our branding SHALL NOT appear on any surface.

### R11 — White-label surface completeness

White-labelled branded pages SHALL cover the market-standard surface set: custom domain with auto-SSL, logo, colour, typography, favicon, login/signup layouts, branded transactional email, branded statements and PDFs, custom help-centre URL, custom legal links, multi-language, per-tenant feature toggles, custom onboarding flow, per-tenant SEO/OG metadata.

### R12 — Mobile parity

The mobile app SHALL achieve parity whether delivered as a wrapper or with native controls. Wrapper parity SHALL hold by construction; native parity SHALL be verified against the shared element contract.

### R13 — Mobile delivery flexibility

It SHALL be possible to move surfaces between wrapper and native implementations without losing parity.

### R14 — Measurable ordering

Each variant SHALL declare a prominence rank per element. Instrumentation SHALL capture element activation frequency, time-to-first-meaningful-action, task completion, mis-tap/undo rate, and accessibility task completion.

### R15 — Efficiency ratchet

Declared rank order SHALL be periodically compared against measured activation order, and variants SHALL be re-ordered on the evidence.

### R16 — Verifiable parity

Parity SHALL be verified automatically: element inventory and order diff against the recorded reference contract, visual regression against dated reference captures, and a flip test asserting that presentation changes only what is declared.

### R17 — No silent extras

An `enhanced-only` capability SHALL NOT ship without confirmed suppression in the parity presentation.

### R18 — Reference drift management

Each reference product SHALL carry a recorded version and review cadence. Reference changes SHALL become scheduled work items.

### R19 — Platform independence

The layer SHALL be realisable independently in Next.js (FWBer), a WordPress theme (UnitedBeats), and the HyperNexus dashboard from one shared specification.

### R20 — Scoped parity for operator tooling

Parity SHALL apply to customer-visible surfaces. Internal operator/developer consoles SHALL be exempt unless explicitly brought into scope.

---

## 4. Non-goals

- Pixel-level copying of competitor visual identity (see R8 and the legal risk).
- Freezing the interface at parity, or treating parity as the product.
- Replacing existing product architecture; this is a presentation layer over it.
- Choosing frameworks, component libraries, or the mobile delivery order (recommendations offered, decisions open).
- Locking the competitor list before sign-off.

---

## 5. Acceptance criteria for the layer as a whole

1. Flipping presentation on any surface visibly changes arrangement and reveals hidden capability, and does not remove anything.
2. Under a white-label tenant in parity mode, no trace of our brand appears anywhere — UI, emails, PDFs, or metadata.
3. CI fails when a capability lacks a disposition, when a parity render diverges from its recorded contract, or when an enhanced-only capability leaks into parity.
4. Restricted affordances are present in every presentation on every surface.
5. A side-by-side of parity mode and the named reference shows the same elements in the same order performing the same function.
