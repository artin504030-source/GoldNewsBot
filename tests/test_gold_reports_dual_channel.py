import unittest
from unittest.mock import patch

import gold_reports


class GoldReportsDualChannelTests(unittest.TestCase):
    @patch.object(gold_reports, "telegram_post")
    def test_report_is_sent_and_silently_pinned_in_both_channels(self, post):
        post.side_effect = [
            {"result": {"message_id": 101}},
            {"result": {"message_id": 201}},
            {"result": {"message_id": 102}},
            {"result": {"message_id": 202}},
        ]
        with patch.object(gold_reports, "TOKEN", "test-token"), \
             patch.object(gold_reports, "CHAT_IDS", ["@main-channel", "@news-channel"]):
            sent = gold_reports.send_telegram("گزارش آزمایشی")

        self.assertEqual(sent, {"@main-channel": 101, "@news-channel": 102})
        self.assertEqual(post.call_count, 4)
        self.assertEqual(post.call_args_list[0].args[1]["chat_id"], "@main-channel")
        self.assertEqual(post.call_args_list[1].args[1]["chat_id"], "@main-channel")
        self.assertEqual(post.call_args_list[1].args[1]["disable_notification"], True)
        self.assertEqual(post.call_args_list[2].args[1]["chat_id"], "@news-channel")
        self.assertEqual(post.call_args_list[3].args[1]["chat_id"], "@news-channel")
        self.assertEqual(post.call_args_list[3].args[1]["disable_notification"], True)

    @patch.object(gold_reports, "telegram_post")
    def test_duplicate_channel_ids_are_sent_only_once(self, post):
        post.side_effect = [
            {"result": {"message_id": 111}},
            {"result": {"message_id": 211}},
        ]
        with patch.object(gold_reports, "TOKEN", "test-token"), \
             patch.object(gold_reports, "CHAT_IDS", list(dict.fromkeys(["@same-channel", "@same-channel"]))):
            sent = gold_reports.send_telegram("گزارش آزمایشی")

        self.assertEqual(sent, {"@same-channel": 111})
        self.assertEqual(post.call_count, 2)


if __name__ == "__main__":
    unittest.main()
