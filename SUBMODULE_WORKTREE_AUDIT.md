# Submodule working-tree audit — Protocol #378

Protocol says: "Ensure the working directories across all modules are clean."
15 submodules have uncommitted content. Audited before touching anything.

## NOT committed — needs the owner's eyes

### bobfilez (204 changes) — MIXED REAL WORK AND APPARENT DAMAGE
    libs/   161 files x 1 line = SUBMODULE POINTER BUMPS (legit, +160/-160)
    core/    33 files, 1295 ins / 1283 del

The core/ changes MIX genuine refactors with systematic parameter-name
stripping:

  -bool AdvancedArchiveManager::merge_volumes(const std::vector<...>& volumes,
  -    const std::filesystem::path& dest_archive) {
  +bool AdvancedArchiveManager::merge_volumes(const std::vector<...>& ,
  +    const std::filesystem::path& ) {

  -void AutoCleanupManager::schedule_maintenance(int interval_days) {
  +void AutoCleanupManager::schedule_maintenance(int ) {

alongside REAL work:
  -std::getenv("BOBFILEZ_SYNC_DB")
  +fo::core::env_lookup("BOBFILEZ_SYNC_DB")     <- genuine refactor
  +result.bitrate = codecpar->bit_rate;          <- FFmpeg integration

DECISION: not committed. Committing would cement the parameter stripping.
Some tool (AST refactor? formatting pass?) stripped parameter names across
many .cpp definitions. Needs the owner to decide whether that was intented.

## Not yet examined
  superdawmcp (429, mostly data/)   warp (73, crates/)
  bobtrader (42)  fwber (38)  freellm (34)  hyperharness (32)
  bobsgameonlinejava (30)  realestatecrm (20)  unitedcore (16)
  HyperNexus2old (12)  bobmani (10)  bgtk (8)  AngelAgent (8)  projectm (7)

## Also found this session
  HyperNexus: 2583 imported_sessions were untracked -> committed
              .hypernexus/edge-cdp-profile/ is 2.4GB -> gitignored
              GitHub push protection flagged placeholder postgres://user:password@
              -> redacted, push succeeded (main = a21e1f5a4d)
