"""Test data."""

# Fixed rates used by the alerts stub to decide "triggered".
# Copied from the README. If the backend stub changes, update them here.
STUB_RATES = {
    "USD/CAD": 1.3650,
    "GBP/USD": 1.2710,
    "EUR/USD": 1.0830,
}


def mocked_rates(usd_cad=1.4271, gbp_usd=1.3212, eur_usd=1.1022) -> list[dict]:
    """A fake /api/rates response for UI tests. Tests change only the rate they care about."""
    as_of = "2026-01-01T00:00:00Z"
    return [
        {"pair": "USD/CAD", "rate": usd_cad, "asOf": as_of},
        {"pair": "GBP/USD", "rate": gbp_usd, "asOf": as_of},
        {"pair": "EUR/USD", "rate": eur_usd, "asOf": as_of},
    ]


def valid_alert(pair="USD/CAD", threshold=1.30, direction="above") -> dict:
    """A valid alert request. Tests change only the field they care about."""
    return {"pair": pair, "threshold": threshold, "direction": direction}
