# Attributions

- Realm database parsing (`scripts/realm_parser.py`) adapted from `crush/parsers/realm_parser.py` in
  [`crush-forensics`](https://github.com/kalink0/crush-forensics) by Marco Neumann (kalink0).
  Licensed under [Apache-2.0](https://github.com/kalink0/crush-forensics/blob/main/LICENSE).
  Vendored with the framework-specific imports replaced by local shims and a `parse_realm_file()`
  entry point added; the upstream copyright and SPDX header are preserved in the file.
  The test store `admin/test/fixtures/format9_nullable_bool.realm` comes from the same project,
  contributed there by jsibitoye.
