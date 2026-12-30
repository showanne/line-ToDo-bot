import os
import unittest
from unittest.mock import Mock

os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from linebot.v3.messaging.models import FlexContainer, FlexMessage, TextMessage

from core.router import MessageRouter
from modules.shared.flex_gallery import (
    FLEX_GALLERY_NOOP_COMMAND,
    build_flex_gallery,
)


def collect_actions(value):
    if isinstance(value, dict):
        action = value.get("action")
        found = [action] if isinstance(action, dict) else []
        for child in value.values():
            found.extend(collect_actions(child))
        return found
    if isinstance(value, list):
        return [action for child in value for action in collect_actions(child)]
    return []


class FlexGalleryTest(unittest.TestCase):
    def test_gallery_covers_all_modules_with_safe_actions(self):
        gallery = build_flex_gallery()

        self.assertEqual(len(gallery), 3)
        bubble_counts = []
        for _, carousel in gallery:
            self.assertEqual(carousel["type"], "carousel")
            bubble_counts.append(len(carousel["contents"]))
            self.assertLessEqual(len(carousel["contents"]), 12)
            self.assertEqual(
                len({bubble["size"] for bubble in carousel["contents"]}),
                1,
            )
            FlexContainer.from_dict(carousel)
            for action in collect_actions(carousel):
                self.assertEqual(action["type"], "message")
                self.assertEqual(action["text"], FLEX_GALLERY_NOOP_COMMAND)

        self.assertEqual(bubble_counts, [7, 7, 12])

    def test_global_command_replies_with_gallery_and_safe_action_notice(self):
        router = MessageRouter()
        messaging_api = Mock()

        router.dispatch_message(
            messaging_api,
            event=None,
            user_id="gallery-user",
            text="卡片展示",
            reply_token="gallery-token",
        )

        request = messaging_api.reply_message.call_args.args[0]
        self.assertEqual(len(request.messages), 4)
        self.assertIsInstance(request.messages[0], TextMessage)
        self.assertEqual(
            request.messages[0].text,
            "以下為各模組的 Flex 卡片展示；卡片內容使用假資料，按鈕不會修改任何資料。",
        )
        self.assertTrue(all(isinstance(message, FlexMessage) for message in request.messages[1:]))

        router.dispatch_message(
            messaging_api,
            event=None,
            user_id="gallery-user",
            text=FLEX_GALLERY_NOOP_COMMAND,
            reply_token="gallery-noop-token",
        )
        noop_request = messaging_api.reply_message.call_args.args[0]
        self.assertEqual(
            noop_request.messages[0].text,
            "這是展示卡片的示意操作，未執行任何資料變更。",
        )


if __name__ == "__main__":
    unittest.main()
