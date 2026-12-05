import os
import unittest

os.environ.setdefault("BOT_TOKEN", "test-token")
os.environ.setdefault("NEWS_CHANNEL_ID", "@test-channel")

from news_bot import detect_importance, is_important_economic_news, is_relevant


class ImportantEconomicNewsPolicyTests(unittest.TestCase):
    def test_high_impact_us_data_is_kept(self):
        self.assertEqual(detect_importance("US CPI report surprises markets", ""), "زیاد")
        self.assertTrue(is_important_economic_news("US CPI report surprises markets"))

    def test_medium_importance_central_bank_news_is_kept(self):
        title = "Federal Reserve signals a change in monetary policy"
        self.assertEqual(detect_importance(title, ""), "متوسط")
        self.assertTrue(is_important_economic_news(title))

    def test_relevant_gold_market_economic_news_is_kept(self):
        title = "Gold prices rally as central bank demand rises"
        self.assertEqual(detect_importance(title, ""), "متوسط")
        self.assertTrue(is_important_economic_news(title))

    def test_low_value_opinion_and_company_items_are_rejected(self):
        self.assertFalse(is_important_economic_news("Opinion: gold market analysis"))
        self.assertFalse(is_important_economic_news("Mining company appoints a new CEO"))

    def test_war_and_geopolitical_stories_are_rejected(self):
        self.assertFalse(is_relevant("Gold rises amid military conflict", "Geopolitical tensions"))
        self.assertFalse(is_relevant("New sanctions announced", "Political measures"))

    def test_ordinary_low_importance_story_is_rejected(self):
        self.assertEqual(detect_importance("A minor market update", ""), "کم")
        self.assertFalse(is_important_economic_news("A minor market update"))


if __name__ == "__main__":
    unittest.main()
