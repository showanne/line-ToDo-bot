from types import SimpleNamespace

from modules.card.flex_templates import create_card_flex, create_card_help_flex
from modules.example.flex_templates import (
    create_example_help_flex,
    create_example_list_flex,
)
from modules.investment.flex_templates import (
    create_investment_detail_flex,
    create_investment_help_flex,
    create_investment_list_flex,
    create_portfolio_summary_flex,
)
from modules.quote.flex_templates import (
    build_quote_flex_message,
    build_quote_help_flex,
    build_quote_success_flex,
)
from modules.shared.flex import create_module_carousel
from modules.todo.flex_templates import (
    create_category_management_flex,
    create_help_flex_message,
    create_item_detail_carousel,
    create_simple_list_flex,
    create_todo_flex_message,
)

FLEX_GALLERY_NOOP_COMMAND = "flex_gallery_noop"


def _bubbles(flex_content):
    if flex_content["type"] == "carousel":
        return flex_content["contents"]
    return [flex_content]


def _disable_actions(bubble):
    if isinstance(bubble, dict):
        action = bubble.get("action")
        if isinstance(action, dict):
            bubble["action"] = {
                "type": "message",
                "label": action.get("label") or "預覽",
                "text": FLEX_GALLERY_NOOP_COMMAND,
            }
        for value in bubble.values():
            _disable_actions(value)
    elif isinstance(bubble, list):
        for value in bubble:
            _disable_actions(value)


def _gallery_carousel(templates):
    bubbles = []
    for template in templates:
        bubbles.extend(_bubbles(template))
    for bubble in bubbles:
        _disable_actions(bubble)
    return create_module_carousel(bubbles)


def build_flex_gallery():
    pending_item = (
        701,
        "完成產品規格與展示稿",
        "",
        False,
        "工作室",
        "",
        "工作",
        "設計",
        "文件,展示",
    )
    done_item = (
        702,
        "整理週會紀錄",
        "",
        True,
        "辦公室",
        "",
        "工作",
        "會議",
        "週報",
    )
    deleted_item = (
        703,
        "寄出活動邀請",
        "",
        False,
        "信箱",
        "",
        "生活",
        "聯絡",
        "",
    )
    quote = {
        "id": 801,
        "content": "好的設計，讓重要的事情自然地被看見。",
        "source": "設計筆記",
        "speaker": "產品團隊",
        "tags": ["設計", "靈感"],
    }

    todo_categories = {
        "工作": 3,
        "生活": 3,
    }
    todo_subcategories = {
        "工作": [("設計", 2), ("會議", 1)],
    }
    todo_help = create_help_flex_message()
    todo_empty_state = create_todo_flex_message([])
    todo_empty_state["size"] = "mega"

    todo_first_page = _gallery_carousel([
        create_todo_flex_message([pending_item, done_item]),
        todo_empty_state,
        create_item_detail_carousel([pending_item], is_new=True),
        create_item_detail_carousel([done_item]),
        create_item_detail_carousel([deleted_item], is_deleted=True),
        create_item_detail_carousel([], is_fail=True),
        create_category_management_flex(todo_categories),
    ])
    todo_second_page = _gallery_carousel([
        create_category_management_flex(
            todo_subcategories,
            is_sub=True,
        ),
        create_simple_list_flex(
            "標籤索引",
            [("設計", 2), ("展示", 1)],
            prefix="#",
            base_command="list",
            next_command="tags",
        ),
        create_simple_list_flex(
            "地點索引",
            [("工作室", 2), ("辦公室", 1)],
            prefix="@",
            base_command="list",
            next_command="places",
        ),
        todo_help,
    ])

    card_profile = {
        "name": "林小安",
        "title": "產品設計師",
        "company": "範例工作室",
        "phone": "0912-345-678",
        "email": "hello@example.com",
        "website": "example.com",
        "note": "此為展示用資料",
    }
    example_item = SimpleNamespace(
        id=1001,
        title="建立新的展示卡片",
        note="這筆資料僅用來預覽 Flex 卡片樣式。",
    )

    other_modules = _gallery_carousel([
        create_portfolio_summary_flex({
            "total_market_value": 125000,
            "total_cost": 110000,
            "total_profit": 15000,
            "total_profit_rate": 13.64,
            "asset_count": 2,
            "by_type": {"台股": 85000, "ETF": 40000},
        }),
        create_investment_detail_flex({
            "id": 901,
            "symbol": "2330",
            "name": "台積電",
            "asset_type": "台股",
            "quantity": 10,
            "cost_price": 520,
            "current_price": 650,
            "purchase_place": "示範帳戶",
            "profit": 1300,
            "profit_rate": 25,
        }),
        create_investment_list_flex([{
            "id": 901,
            "symbol": "2330",
            "name": "台積電",
            "profit": 1300,
            "profit_rate": 25,
            "quantity": 10,
            "cost_price": 520,
            "current_price": 650,
        }]),
        create_investment_help_flex(),
        build_quote_flex_message([quote]),
        build_quote_success_flex(quote),
        build_quote_help_flex(),
        create_card_flex(card_profile),
        create_card_help_flex(),
        create_example_list_flex([example_item]),
        create_example_list_flex([]),
        create_example_help_flex(),
    ])

    return [
        ("待辦卡片展示（1/2）", todo_first_page),
        ("待辦卡片展示（2/2）", todo_second_page),
        ("投資、佳句、名片與範例卡片展示", other_modules),
    ]
