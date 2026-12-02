# Performance tests

k6 load tests against a locally-running reference app. Safety-capped
(max VUs, short duration) so they never hammer shared infra.

Run: `python scripts/pib.py run performance` (requires k6 + local app)
