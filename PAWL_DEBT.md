# Pawl debt log

Append-only record of every baseline change, newest last. Pawl writes this
file. A human reviews every entry marked LOOSENED.

- **2026-12-25 · v9.0.1 release bump (owner-approved):** Updated expected version string assertions from `"9.0.0"` to `"9.0.1"` in `pkg/psy_types/psy_types_tests.blood` and `pkg/psy_mcp/psy_mcp_tests.blood` to match `VERSION`, all 9 `package.blood` manifests, and `psy_types.VERSION`. No ratchet thresholds loosened.
