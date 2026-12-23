import unittest

from modules.shared.commands import matches_command
from modules.shared.flex import (
    create_action_button,
    create_empty_state,
    create_module_bubble,
    create_module_carousel,
    create_navigation_footer,
)
from modules.quote.flex_templates import build_quote_flex_message


class SharedModuleUiTest(unittest.TestCase):
    def test_common_commands_normalize_case_and_whitespace(self):
        self.assertTrue(matches_command("  HELP ", "help"))
        self.assertTrue(matches_command("列出佳句", "list", aliases=("列出佳句",)))
        self.assertFalse(matches_command("help me", "help"))

    def test_module_bubble_has_standard_header_and_body(self):
        bubble = create_module_bubble(
            "Demo",
            [{"type": "text", "text": "Item"}],
        )

        self.assertEqual(bubble["type"], "bubble")
        self.assertEqual(bubble["header"]["contents"][0]["text"], "Demo")
        self.assertEqual(bubble["body"]["contents"][0]["text"], "Item")

    def test_carousel_wraps_multiple_bubbles_and_keeps_single_bubble(self):
        first = create_module_bubble("One", [])
        second = create_module_bubble("Two", [])

        self.assertIs(create_module_carousel([first]), first)
        self.assertEqual(create_module_carousel([first, second])["type"], "carousel")

    def test_empty_state_includes_next_step_action(self):
        empty = create_empty_state("Empty", "No items", "Add", "新增")

        self.assertEqual(empty["body"]["contents"][0]["text"], "No items")
        self.assertEqual(
            empty["footer"]["contents"][0]["contents"][0]["action"]["text"],
            "新增",
        )

    def test_postback_button_uses_postback_data(self):
        button = create_action_button("Delete", "delete:1", action_type="postback")

        self.assertEqual(button["action"]["type"], "postback")
        self.assertEqual(button["action"]["data"], "delete:1")

    def test_navigation_footer_groups_actions_by_two_columns(self):
        footer = create_navigation_footer([
            {"label": "A", "value": "a"},
            {"label": "B", "value": "b"},
            {"label": "C", "value": "c"},
        ])

        self.assertEqual(len(footer["contents"]), 3)

    def test_quote_list_uses_shared_card_structure(self):
        card = build_quote_flex_message([
            {
                "id": 8,
                "content": "Keep going",
                "source": "Example",
                "speaker": "Author",
                "tags": ["focus"],
            }
        ])

        self.assertEqual(card["type"], "bubble")
        self.assertEqual(card["header"]["contents"][0]["text"], "💬 佳句紀錄")
        self.assertEqual(card["footer"]["contents"][0]["contents"][0]["action"]["data"], "edit_quote:8")


if __name__ == "__main__":
    unittest.main()
