import unittest
from datetime import datetime, timezone
from unittest.mock import patch

import requests
import gold_reports


class _FakeResponse:
    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload


class GoldReportsFallbackTests(unittest.TestCase):
    def test_showmytrades_payload_is_normalized_to_kabul_time(self):
        now = datetime.now(timezone.utc).isoformat()
        payload = {
            "generated_at": now,
            "events": [{
                "time": "2026-12-08T13:30:00Z",
                "currency": "USD",
                "impact": "high",
                "title": "US CPI",
                "forecast": "0.3%",
                "previous": "0.2%",
                "actual": "",
                "confidence": "official",
                "status": "scheduled",
                "id": "usd-cpi.20261208T1330",
            }],
        }
        with patch.object(gold_reports.requests, "get", return_value=_FakeResponse(payload)):
            events = gold_reports.get_showmytrades_calendar(days=30)

        self.assertEqual(len(events), 1)
        event = events[0]
        self.assertEqual(event["source_name"], "ShowMyTrades")
        self.assertEqual(event["impact"], "high")
        self.assertEqual(event["forecast"], "0.3%")
        self.assertEqual(event["datetime_kabul"], "2026-12-08T18:00:00+04:30")
        self.assertEqual(event["source_scope"], "independent_fallback")

    def test_stale_fallback_data_is_rejected(self):
        payload = {
            "generated_at": "2020-01-01T00:00:00Z",
            "events": [{
                "time": "2026-12-08T13:30:00Z",
                "currency": "USD",
                "impact": "high",
                "title": "US CPI",
            }],
        }
        with patch.object(gold_reports.requests, "get", return_value=_FakeResponse(payload)):
            with self.assertRaises(RuntimeError):
                gold_reports.get_showmytrades_calendar()

    def test_forex_factory_failure_uses_independent_fallback(self):
        sample = [{
            "date": "2026-12-08",
            "datetime_utc": "2026-12-08T13:30:00+00:00",
            "datetime_kabul": "2026-12-08T18:00:00+04:30",
            "title": "US CPI",
            "currency": "USD",
            "impact": "high",
            "actual": "",
            "forecast": "0.3%",
            "previous": "0.2%",
            "all_day": False,
            "source_name": "ShowMyTrades",
            "source_scope": "independent_fallback",
        }]
        with patch.object(gold_reports, "get_calendar", side_effect=requests.exceptions.HTTPError("403")), \
             patch.object(gold_reports, "get_showmytrades_calendar", return_value=sample):
            events, available = gold_reports.fetch_calendar_for_run(
                datetime(2026, 12, 5, 9, 0, tzinfo=gold_reports.KABUL), "monitor"
            )

        self.assertTrue(available)
        self.assertEqual(events[0]["source_name"], "ShowMyTrades")


if __name__ == "__main__":
    unittest.main()
