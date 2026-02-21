"""Real-time currency exchange rate module.

Fetches live exchange rates from a free public API and caches them
for the duration of the application session. Supports any currency pair.
"""

from __future__ import annotations

import time
from typing import Dict, Optional

import requests

# Free API — no key required, supports 150+ currencies including VND
# https://github.com/fawazahmed0/exchange-api
_API_URL = "https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/{base}.json"
_FALLBACK_URL = "https://latest.currency-api.pages.dev/v1/currencies/{base}.json"

# Hardcoded fallback rates in case the API is unreachable
_FALLBACK_RATES: Dict[str, float] = {
    "usd": 27000.0,
    "eur": 30000.0,
    "vnd": 1.0,
}

# Cache: stores rates with a timestamp
_cached_rates: Dict[str, float] = {}
_cache_timestamp: float = 0.0
_CACHE_TTL_SECONDS: float = 3600.0  # Refresh rates every 1 hour


def _fetch_rates_from_api(target: str = "vnd") -> Dict[str, float]:
    """Fetch all exchange rates relative to a target currency from the free API."""
    target = target.lower()

    for url_template in [_API_URL, _FALLBACK_URL]:
        try:
            url = url_template.format(base=target)
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
            data = resp.json()

            # The API returns: { "date": "...", "<target>": { "usd": 0.000039, ... } }
            rates_raw = data.get(target, {})
            if not rates_raw:
                continue

            # We need: how many VND per 1 unit of foreign currency
            # API gives: how many foreign units per 1 VND
            # So we invert: rate_to_vnd = 1 / rate_from_vnd
            rates_to_vnd: Dict[str, float] = {}
            for currency, rate_value in rates_raw.items():
                if isinstance(rate_value, (int, float)) and rate_value > 0:
                    rates_to_vnd[currency] = 1.0 / rate_value

            # VND → VND is always 1
            rates_to_vnd["vnd"] = 1.0

            print(f"📊 Tỷ giá real-time đã cập nhật ({len(rates_to_vnd)} loại tiền tệ)")
            return rates_to_vnd

        except Exception as e:
            print(f"Exchange rate API error ({url_template.split('/')[2]}): {e}")
            continue

    return {}


def get_exchange_rates() -> Dict[str, float]:
    """Return cached exchange rates (to VND), refreshing if stale."""
    global _cached_rates, _cache_timestamp

    if _cached_rates and (time.time() - _cache_timestamp) < _CACHE_TTL_SECONDS:
        return _cached_rates

    fresh_rates = _fetch_rates_from_api("vnd")
    if fresh_rates:
        _cached_rates = fresh_rates
        _cache_timestamp = time.time()
        return _cached_rates

    # If API fails and we have old cache, keep using it
    if _cached_rates:
        print("⚠️ Dùng tỷ giá từ cache cũ (API không phản hồi)")
        return _cached_rates

    # Last resort: hardcoded fallback
    print("⚠️ Dùng tỷ giá mặc định (không kết nối được API)")
    return _FALLBACK_RATES


def convert_to_vnd(price: float, currency: str) -> float:
    """Convert a price from any currency to VND using real-time rates."""
    currency = currency.lower()

    if currency == "vnd":
        return price

    rates = get_exchange_rates()
    rate = rates.get(currency)

    if rate is not None:
        return price * rate

    # Unknown currency — try USD as fallback
    print(f"⚠️ Không tìm thấy tỷ giá cho '{currency.upper()}'. Dùng tỷ giá USD thay thế.")
    usd_rate = rates.get("usd", _FALLBACK_RATES["usd"])
    return price * usd_rate
