# Taint Firewall and hash-chained Receipt Chain

We enforce indirect prompt-injection defense at runtime via provenance-tagged `TaintFirewall` data-flow rules and per-Seat `CapabilityManifest` rate/fanout limits that trip Pawl Catch on violation, rather than relying on model compliance alone. Every executed action appends to a hash-chained `ReceiptChain` binding actor, policy digest, pre-state, action, conformal decision, post-state, and visual digest into tamper-evident proof records.

## Consequences

- Pure `caps: []` validation in `pkg/psy_domain/taint_firewall.blood` guarantees deterministic fail-closed blocking across all backends.
- Any reordering, dropped entry, or mutated field breaks hash verification immediately.
