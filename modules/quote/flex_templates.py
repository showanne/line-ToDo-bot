from modules.shared.flex import (
    MODULE_COLORS,
    create_action_row,
    create_module_bubble,
    create_module_carousel,
    create_module_header,
    create_navigation_footer,
)


def _quote_values(quote):
    if isinstance(quote, dict):
        return (
            quote.get("id"),
            quote.get("content", ""),
            quote.get("source") or "未填",
            quote.get("speaker") or "未填",
            quote.get("tags", []),
        )

    tags = getattr(quote, "tags", None) or []
    return (
        getattr(quote, "id", None),
        getattr(quote, "content", ""),
        getattr(quote, "source", None) or "未填",
        getattr(quote, "speaker", None) or "未填",
        [tag.name if hasattr(tag, "name") else str(tag) for tag in tags],
    )


QUOTE_HEADER_BG = MODULE_COLORS["header"]
QUOTE_HEADER_BG_ALT = MODULE_COLORS["header_alt"]
QUOTE_ACTION_PRIMARY = MODULE_COLORS["primary"]
QUOTE_ACTION_SECONDARY = MODULE_COLORS["danger"]
QUOTE_TAG_BG = "#EEF4E8"
QUOTE_TAG_TEXT = "#365C44"


def create_quote_navigation_footer():
    return create_navigation_footer([
        {"label": "📜 列出佳句", "value": "列出佳句", "style": "link"},
        {"label": "🔍 幫助", "value": "help", "style": "link"},
        {"label": "➕ 新增佳句", "value": "新增佳句", "style": "link"},
        {"label": "💬 佳句模式", "value": "@佳句", "style": "link"},
    ])


def _quote_tag_pills(tags):
    if not tags:
        return []

    return [{
        "type": "box",
        "layout": "vertical",
        "backgroundColor": QUOTE_TAG_BG,
        "cornerRadius": "sm",
        "paddingAll": "4px",
        "margin": "sm",
        "contents": [
            {"type": "text", "text": f"#{tag}", "color": QUOTE_TAG_TEXT, "size": "xxs", "align": "center"}
        ]
    } for tag in tags]


def build_quote_help_flex():
    return {
        "type": "bubble",
        "size": "kilo",
        "header": create_module_header("💡 佳句助手說明", QUOTE_HEADER_BG_ALT),
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                {
                    "type": "text",
                    "text": "1. 快速新增",
                    "weight": "bold",
                    "size": "sm",
                    "color": "#2F5D50"
                },
                {
                    "type": "text",
                    "text": "輸入：新增佳句\n再依序回覆內容、出處、誰說的、標籤即可。",
                    "size": "xs",
                    "color": "#555555",
                    "wrap": True
                },
                {
                    "type": "separator",
                    "margin": "sm",
                    "color": "#EEEEEE"
                },
                {
                    "type": "text",
                    "text": "2. 一行速記格式",
                    "weight": "bold",
                    "size": "sm",
                    "color": "#2F5D50"
                },
                {
                    "type": "text",
                    "text": "範例：佳句 + 人生如逆旅，我亦是行人 + 《論語》 + 孔子 + #人生 #哲學",
                    "size": "xs",
                    "color": "#555555",
                    "wrap": True
                },
                {
                    "type": "separator",
                    "margin": "sm",
                    "color": "#EEEEEE"
                },
                {
                    "type": "text",
                    "text": "3. 列表與維護",
                    "weight": "bold",
                    "size": "sm",
                    "color": "#2F5D50"
                },
                {
                    "type": "text",
                    "text": "• 輸入 列出佳句 可以查看收藏列表\n• 輸入 佳句數量 看目前筆數\n• 輸入 編輯佳句 5 或 刪除佳句 5 來修改/移除",
                    "size": "xs",
                    "color": "#555555",
                    "wrap": True
                }
            ]
        },
        "footer": create_quote_navigation_footer()
    }


def build_quote_success_flex(quote):
    quote_id, content, source, speaker, tags = _quote_values(quote)

    return create_module_bubble(
        "✅ 已新增佳句",
        [
            {
                "type": "text",
                "text": content,
                "wrap": True,
                "size": "lg",
                "weight": "bold",
                "color": MODULE_COLORS["text"],
            },
            {
                "type": "box",
                "layout": "horizontal",
                "contents": [
                    {"type": "text", "text": "🗂️ 出處", "size": "xs", "color": MODULE_COLORS["muted"], "flex": 1},
                    {"type": "text", "text": source, "size": "xs", "weight": "bold", "align": "end", "flex": 2},
                ],
            },
            {
                "type": "box",
                "layout": "horizontal",
                "contents": [
                    {"type": "text", "text": "🧑‍💼 誰說的", "size": "xs", "color": MODULE_COLORS["muted"], "flex": 1},
                    {"type": "text", "text": speaker, "size": "xs", "weight": "bold", "align": "end", "flex": 2},
                ],
            },
            {
                "type": "box",
                "layout": "horizontal",
                "wrap": True,
                "spacing": "sm",
                "contents": _quote_tag_pills(tags),
            },
        ],
        footer_contents=[
            create_action_row([
                {
                    "label": "編輯",
                    "value": f"edit_quote:{quote_id}",
                    "type": "postback",
                    "style": "primary",
                    "color": QUOTE_ACTION_PRIMARY,
                },
                {
                    "label": "刪除",
                    "value": f"delete_quote:{quote_id}",
                    "type": "postback",
                    "style": "secondary",
                    "color": QUOTE_ACTION_SECONDARY,
                },
            ]),
            create_quote_navigation_footer(),
        ],
        header_color=QUOTE_HEADER_BG,
    )


def build_quote_flex_message(quotes):
    if not quotes:
        return None

    cards = []
    for q in quotes:
        q_id, content, source, speaker, tags = _quote_values(q)
        cards.append(
            create_module_bubble(
                "💬 佳句紀錄",
                [
                    {
                        "type": "text",
                        "text": content,
                        "wrap": True,
                        "size": "lg",
                        "weight": "bold",
                        "color": "#1f2937"
                    },
                    {
                        "type": "box",
                        "layout": "horizontal",
                        "contents": [
                            {"type": "text", "text": "🗂️ 出處", "size": "xs", "color": "#888888", "flex": 1},
                            {"type": "text", "text": source, "size": "xs", "weight": "bold", "align": "end", "flex": 2}
                        ]
                    },
                    {
                        "type": "box",
                        "layout": "horizontal",
                        "contents": [
                            {"type": "text", "text": "🧑‍💼 誰說的", "size": "xs", "color": "#888888", "flex": 1},
                            {"type": "text", "text": speaker, "size": "xs", "weight": "bold", "align": "end", "flex": 2}
                        ]
                    },
                    {
                        "type": "box",
                        "layout": "horizontal",
                        "wrap": True,
                        "spacing": "sm",
                        "contents": _quote_tag_pills(tags)
                    }
                ],
                footer_contents=[
                    create_action_row([
                        {
                            "label": "編輯",
                            "value": f"edit_quote:{q_id}",
                            "type": "postback",
                            "style": "primary",
                            "color": QUOTE_ACTION_PRIMARY,
                        },
                        {
                            "label": "刪除",
                            "value": f"delete_quote:{q_id}",
                            "type": "postback",
                            "style": "secondary",
                            "color": QUOTE_ACTION_SECONDARY,
                        },
                    ]),
                    create_quote_navigation_footer(),
                ],
                header_color=QUOTE_HEADER_BG_ALT,
            )
        )

    return create_module_carousel(cards)
