# Tenant-Zero Rehearsal — Customer-Path Scorecard (2026-12-05)
"Rehearse tenant-zero as the customer" (consensus plan item 3). Only what a
customer gets: credentials -> login -> workflow -> export. $1 test-pay leg
pending Robert (payment approval in the moment). Timed where measurable.

## Results by leg
| Leg | Result | Detail |
|---|---|---|
| 0. $1 test pay | PENDING | needs Robert's payment approval in the moment (Mercury card test) |
| 1. Credentials / provision | PASS (with R-4) | UI "Provision a tenant" works end-to-end: provisioned `qa-audit-test-rehearsal`, 1 layer, identities generated. Agent private keys returned ONCE in the network response only |
| 2. Unaided login | PASS (37ms) | paste token in Config -> workspace unlocks in 37ms. Logged-out UX tells you where to paste (Config -> Gateway token) |
| 3. Workflow on messy sample data | NOT RUN | depends on the named workflow (Kennedy's not named yet); stand-in = Summit Realty import demo kit |
| 4. Export | PASS | "exported tenant demo v0.42.4" - real bundle produced |

## Findings
- **R-1** [onboarding]: no self-serve signup/request-access path. A stranger sees
  the gate + instructions but no way to become a customer. Acceptable for
  tenant-zero's manual onboarding; blocker for anything beyond.
- **R-2** [FIXED in v0.42.5]: gateway-token save toasted success for garbage
  tokens while the workspace stayed gated. Now probes the auth gate: accepted /
  REJECTED (stays gated) / could not verify - server unreachable. Verified live.
- **R-3** [exit]: no tenant teardown - no DELETE route for tenants (only
  connectors/spaces). The rehearsal tenant is labeled [QA-AUDIT-TEST] and will
  persist. Exit/teardown is an unmeasured cost the consensus flagged.
- **R-4** [custody]: agent private keys are only capturable from the network
  response (the UI says "check the network response to store them"). No UI path
  to download/store key material. Workable for manual owner onboarding.

## Verdict
Customer path is FAST and functional where it exists (37ms login, working
provision, working export, honest error surfacing after R-2). The gaps are all
at the edges: getting in (R-1), getting keys (R-4), getting out (R-3), and the
untested pay leg (R-0). None require new capability to sell tenant-zero; all
four belong on the onboarding runbook.
