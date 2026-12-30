import unittest

from linebot.v3.messaging.models import FlexContainer

from modules.shared.flex import (
    FLEX_LAYOUT,
    create_action_button,
    create_action_row,
    create_filter_chip,
    create_module_bubble,
    create_navigation_footer,
    create_tag_pill,
)


class SharedFlexLayoutTest(unittest.TestCase):
    def test_action_rows_use_standard_height_and_spacing(self):
        row = create_action_row([
            {"label": "Save", "value": "save"},
            {"label": "Cancel", "value": "cancel"},
        ])

        self.assertEqual(row["spacing"], FLEX_LAYOUT["action_row_spacing"])
        self.assertEqual(
            [button["height"] for button in row["contents"]],
            [FLEX_LAYOUT["button_height"], FLEX_LAYOUT["button_height"]],
        )
        self.assertEqual(
            create_action_button("Open", "open")["height"],
            FLEX_LAYOUT["button_height"],
        )

    def test_navigation_uses_compact_buttons_and_shared_spacing(self):
        footer = create_navigation_footer([
            {"label": "List", "value": "list"},
            {"label": "Help", "value": "help"},
        ])
        buttons = footer["contents"][1]["contents"]

        self.assertEqual(footer["margin"], FLEX_LAYOUT["navigation_margin"])
        self.assertEqual(
            footer["contents"][0]["margin"],
            FLEX_LAYOUT["navigation_separator_margin"],
        )
        self.assertEqual(
            [button["height"] for button in buttons],
            [FLEX_LAYOUT["button_height"], FLEX_LAYOUT["button_height"]],
        )

    def test_filter_chips_are_interactive_but_tag_pills_are_not(self):
        filter_chip = create_filter_chip("Focus", "list #focus", color="#5D4037")
        tag_pill = create_tag_pill("#focus", color="#5B437A")
        bubble = create_module_bubble("Labels", [filter_chip, tag_pill])

        self.assertIn("action", filter_chip)
        self.assertEqual(filter_chip["cornerRadius"], "md")
        self.assertNotIn("action", tag_pill)
        self.assertEqual(tag_pill["cornerRadius"], "full")
        FlexContainer.from_dict(bubble)

    def test_bubble_uses_shared_body_and_footer_spacing(self):
        bubble = create_module_bubble(
            "Title",
            [{"type": "text", "text": "Body"}],
            footer_contents=[{"type": "text", "text": "Footer"}],
        )

        self.assertEqual(
            bubble["header"]["paddingAll"],
            FLEX_LAYOUT["header_padding"],
        )
        self.assertEqual(
            bubble["body"]["spacing"],
            FLEX_LAYOUT["body_spacing"],
        )
        self.assertEqual(
            bubble["footer"]["spacing"],
            FLEX_LAYOUT["footer_spacing"],
        )


if __name__ == "__main__":
    unittest.main()
