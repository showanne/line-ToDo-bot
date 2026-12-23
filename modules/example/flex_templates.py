from linebot.v3.messaging.models import QuickReply, QuickReplyItem, MessageAction


def get_example_quick_reply():
    return QuickReply(
        items=[
            QuickReplyItem(action=MessageAction(label="新增", text="新增")),
            QuickReplyItem(action=MessageAction(label="清單", text="list")),
            QuickReplyItem(action=MessageAction(label="說明", text="help")),
        ]
    )


def create_example_help_flex():
    return {
        "type": "bubble",
        "body": {
            "type": "box",
            "layout": "vertical",
            "contents": [
                {"type": "text", "text": "範例模組", "weight": "bold", "size": "lg"},
                {"type": "text", "text": "新增：逐步建立範例資料", "size": "sm", "wrap": True},
                {"type": "text", "text": "list：列出資料", "size": "sm", "wrap": True},
                {"type": "text", "text": "取消：清除目前對話", "size": "sm", "wrap": True},
            ],
        },
    }
