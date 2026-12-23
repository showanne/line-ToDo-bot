from linebot.v3.messaging.models import QuickReply, QuickReplyItem, MessageAction

from modules.shared.flex import (
    MODULE_COLORS,
    create_action_row,
    create_empty_state,
    create_module_bubble,
    create_module_carousel,
    create_navigation_footer,
)


def get_example_quick_reply():
    return QuickReply(
        items=[
            QuickReplyItem(action=MessageAction(label="新增", text="新增")),
            QuickReplyItem(action=MessageAction(label="清單", text="list")),
            QuickReplyItem(action=MessageAction(label="說明", text="help")),
        ]
    )


def create_example_list_flex(items):
    if not items:
        return create_empty_state(
            "🧩 範例資料",
            "目前沒有資料，新增一筆開始使用。",
            "➕ 新增",
            "新增",
        )

    bubbles = []
    for item in items:
        body = [
            {
                "type": "text",
                "text": item.title,
                "size": "lg",
                "weight": "bold",
                "color": MODULE_COLORS["text"],
                "wrap": True,
            }
        ]
        if item.note:
            body.append(
                {
                    "type": "text",
                    "text": item.note,
                    "size": "sm",
                    "color": MODULE_COLORS["muted"],
                    "wrap": True,
                }
            )
        bubbles.append(
            create_module_bubble(
                "🧩 範例資料",
                body,
                footer_contents=[
                    create_action_row(
                        [
                            {
                                "label": "🗑️ 刪除",
                                "value": f"delete_example:{item.id}",
                                "type": "postback",
                                "style": "secondary",
                                "color": MODULE_COLORS["danger"],
                            }
                        ]
                    ),
                    create_navigation_footer(
                        [{"label": "➕ 新增", "value": "新增", "style": "primary", "color": MODULE_COLORS["primary"]}]
                    ),
                ],
            )
        )
    return create_module_carousel(bubbles)


def create_example_help_flex():
    return create_module_bubble(
        "🧩 範例模組說明",
        [
            {"type": "text", "text": "新增：逐步建立範例資料", "size": "sm", "wrap": True},
            {"type": "text", "text": "list：列出資料", "size": "sm", "wrap": True},
            {"type": "text", "text": "取消：清除目前對話", "size": "sm", "wrap": True},
        ],
        header_color=MODULE_COLORS["header_alt"],
    )
