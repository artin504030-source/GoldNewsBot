import unittest

from market_digest import MARKET_BUCKETS, build_multi_market_digest, categorize_news, is_economic_item


class MarketDigestPolicyTests(unittest.TestCase):
    def test_geopolitics_is_not_a_market_category(self):
        self.assertNotIn("geopolitics", MARKET_BUCKETS)

    def test_conflict_and_sanctions_news_are_excluded(self):
        for item in (
            {"title": "Gold rises as war dominates headlines", "summary": "Political conflict"},
            {"title": "Gold rises as sanctions dominate headlines", "summary": "Military measures"},
        ):
            self.assertFalse(is_economic_item(item))
            self.assertEqual(categorize_news(item)["categories"], [])

    def test_economic_news_remains_in_digest(self):
        item = {"title": "US CPI inflation slows, lifting gold prices", "summary": "Consumer price index report"}
        self.assertTrue(is_economic_item(item))
        result = build_multi_market_digest([item], [], "2026-12-04 12:00 Kabul")
        self.assertIn("Gold Channel | XAU", result["message"])
        self.assertIn(item["title"], result["message"])
        self.assertNotIn("ژئوپلیتیک", result["message"])


if __name__ == "__main__":
    unittest.main()
