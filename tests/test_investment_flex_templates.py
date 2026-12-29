import unittest

from linebot.v3.messaging.models import FlexContainer

from modules.investment.flex_templates import create_investment_list_flex


class InvestmentFlexTemplateTest(unittest.TestCase):
    def test_list_actions_use_shared_button_dimensions_and_keep_commands(self):
        result = create_investment_list_flex([
            {
                "id": 42,
                "symbol": "2330",
                "name": "Asset",
                "profit": 1000,
                "profit_rate": 2.5,
                "quantity": 10,
                "cost_price": 500,
                "current_price": 600,
            }
        ])

        FlexContainer.from_dict(result)
        buttons = result["body"]["contents"][0]["contents"][2]["contents"]

        self.assertEqual(
            [button["height"] for button in buttons],
            ["md", "md"],
        )
        self.assertEqual(
            [button["action"]["text"] for button in buttons],
            ["更新 2330 ", "刪除投資 42"],
        )


if __name__ == "__main__":
    unittest.main()
