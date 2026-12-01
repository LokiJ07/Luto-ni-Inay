# v4.1 Alpha 2 — core implementation notes

Baseline: Alpha 1 Android regression at 8d4eb82dcb0ee2cae323c78a4ce80521d546c355 succeeded; iOS check cancelled. New exact-head tests are required.

Implemented:
- schema 2 life profile, persistent profile ID/revision/timestamp and FNV-1a checksum (corruption detection, not authentication); non-destructive schema 1 migration with raw backup; protect unsupported newer schema in primary or recovery; previous-good recovery.
- Stable item IDs and explicit piece/portion/pack units, expanded beyond starter crops. Grouped supply packs remain gameplay units, not physical weights.
- Persisted reserve/settle primitives: only available stock can be reserved, settlement consumes at most the held amount, returns unused stock, duplicate settlement blocked, reservation survives reload; no arbitrary production outputs. These are core primitives, not yet wired to cooking gestures.
- Active clock buffers ordinary ticks and checkpoints every 15 seconds, immediately on growth-day boundaries/actions and when leaving/backgrounding. Abrupt termination can lose up to the latest checkpoint interval of ordinary clock progress. Crop stage art rerendered only when stage changes. Track planted-day and harvest count for new plots; migrated historical values remain unknown/zero.
- Story epilogue now offers an explicit life preview link; original Continue cooking retained.

Validation: isolated JS syntax and core smoke tests passed before commit. Expanded browser tests cover schema1 preservation/idempotence, invalid amounts, interrupted reservation, cancellation, conservation, failed storage writes, future schema preservation, checksum corruption and midnight/sleep. Full CI pending.

Still required: canonical legacy compatibility adapter and currency ledger; reconciliation of legacy pantry without duplicated stock/balance; per-batch freshness/provenance; stock acquisition UI; recipe requirements/actual consumption/output for 19 recipes; persistent meat/egg reserve outputs; slots/export/import; optional offline farm growth; renderer benchmark; full visual/device QA. The inventory ledger is not a finished unified player profile. No v4.2 world implementation, no production release or main merge. All 68 approvals and 20 audit gates remain authoritative.
