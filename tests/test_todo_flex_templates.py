import unittest

from linebot.v3.messaging.models import FlexContainer

from modules.todo.flex_templates import (
    create_category_management_flex,
    create_context_navigation_footer,
    create_item_detail_carousel,
    create_simple_list_flex,
    create_todo_flex_message,
)


def make_item(item_id, category="工作"):
    return (item_id, f"事項 {item_id}", "", False, "", "", category, "", "")


def action_texts(value):
    found = []
    if isinstance(value, dict):
        action = value.get("action")
        if action and action.get("type") == "message":
            found.append(action.get("text"))
        for child in value.values():
            found.extend(action_texts(child))
    elif isinstance(value, list):
        for child in value:
            found.extend(action_texts(child))
    return found


def button_heights(value):
    if isinstance(value, dict):
        heights = [value["height"]] if value.get("type") == "button" else []
        for child in value.values():
            heights.extend(button_heights(child))
        return heights
    if isinstance(value, list):
        return [height for child in value for height in button_heights(child)]
    return []


class TodoFlexTemplateTest(unittest.TestCase):
    def test_todo_list_uses_three_records_and_nine_bubbles_before_next_page(self):
        result = create_todo_flex_message(
            [make_item(index, f"分類 {index}") for index in range(10)]
        )

        self.assertEqual(len(result["contents"]), 10)
        self.assertEqual(result["contents"][-1]["header"]["contents"][0]["text"], "下一頁")
        self.assertIn("list @9", action_texts(result))
        FlexContainer.from_dict(result)

    def test_detail_carousel_limits_results_to_nine_plus_summary(self):
        result = create_item_detail_carousel(
            [make_item(index) for index in range(10)],
            is_new=True,
        )

        self.assertEqual(len(result["contents"]), 10)
        self.assertEqual(
            result["contents"][-1]["header"]["contents"][0]["text"],
            "還有更多事項",
        )
        FlexContainer.from_dict(result)

    def test_category_and_tag_lists_share_nine_bubble_pagination(self):
        categories = {
            f"分類 {index}": [(f"子類 {index}", 0)]
            for index in range(10)
        }
        category_result = create_category_management_flex(
            categories,
            is_sub=True,
            base_command="subcat",
        )
        main_category_result = create_category_management_flex(
            {f"分類 {index}": 0 for index in range(40)},
            base_command="categories",
        )
        tag_result = create_simple_list_flex(
            "標籤清單",
            [(f"標籤{index}", 0) for index in range(181)],
            prefix="#",
            base_command="list",
            offset=0,
            next_command="tags",
        )

        for result in (category_result, main_category_result, tag_result):
            self.assertEqual(len(result["contents"]), 10)
            self.assertTrue(any(value.endswith("@9") for value in action_texts(result)))
            self.assertTrue(button_heights(result))
            self.assertTrue(all(height == "sm" for height in button_heights(result)))
            FlexContainer.from_dict(result)

        filter_chip = tag_result["contents"][0]["body"]["contents"][0]["contents"][0]
        self.assertIn("action", filter_chip)
        self.assertEqual(filter_chip["cornerRadius"], "md")
        self.assertEqual(filter_chip["borderWidth"], "light")

    def test_navigation_footer_uses_two_column_rows(self):
        footer = create_context_navigation_footer("main")

        self.assertEqual(len(footer["contents"]), 3)
        self.assertEqual(
            [button["height"] for row in footer["contents"][1:] for button in row["contents"]],
            ["sm", "sm", "sm", "sm"],
        )


if __name__ == "__main__":
    unittest.main()
