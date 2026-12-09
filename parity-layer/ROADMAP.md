# ROADMAP — Parity Layer & Portfolio UI

Long-term milestones. Immediate work lives in `TODO.md`. Version string sourced from `VERSION.md`, never hardcoded.

## Now (Tier 1)

- **Parity layer foundations** — element registry schema, capability disposition enum, presentation × variant × theme resolver, the `standard`/`advanced` switch. See `docs/ai/design/PARITY_LAYER_ARCHITECTURE.md`.
- **Dashboard consolidation** — 87 `/dashboard/*` pages → ~8 consolidated panels in `standard` view, existing surface preserved in `advanced`. See `docs/ai/design/DASHBOARD_CONSOLIDATION.md`.
- **Competitive element audit** — blocked on sign-off of `docs/ai/design/COMPETITOR_SHORTLIST.md`.

## Next (Tier 2)

- White-label theme completeness per shortlist §2b (custom domain + auto-SSL, branded login layouts, branded email/PDF, per-tenant toggles, multi-language).
- Mobile wrapper parity first; native parity by shared element contract (architecture §9).
- Parity CI gates: element inventory/order diff, visual regression against dated reference captures, flip test, white-label leak test (architecture §11).

## Later (Tier 3, never starved)

- Ordering-experiment variant (same capabilities, different prioritisation) to validate the efficiency ratchet.
- Reference drift register with per-competitor review cadence.
- Extend the layer from FWBer to UnitedBeats (WordPress theme) and HyperNexus dashboard independently from one shared spec (R19).

## Open decisions (need user)

1. Sign-off on competitor pairings (shortlist §4).
2. Where the switch lives: per-user, per-tenant, demo-only, or public.
3. Legal read on trade dress / copyright before public launch.
4. Muse.ai authentication (§2 of the master directive is blocked without it).
