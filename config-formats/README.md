# Configuration formats

Schema-validated configuration files for applications and platform services.

| Path | Purpose |
|------|---------|
| `schemas/` | JSON Schemas (app-config, slo) + fixtures |
| `yaml/` | YAML config examples (reference-app per env) |
| `json/` | JSON config examples |

All data files validate against `schemas/*.schema.json` via the
`json-schema` check in the test matrix. Fixtures under `schemas/fixtures/`
include valid AND invalid examples (negative testing).
