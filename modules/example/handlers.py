from modules.base_module import BaseModule
from modules.example import models as db
from modules.example.api import example_api
from modules.example.flex_templates import (
    create_example_help_flex,
    get_example_quick_reply,
)


class ExampleModule(BaseModule):
    @property
    def name(self) -> str:
        return "example"

    @property
    def display_name(self) -> str:
        return "🧩 範例模組"

    def get_blueprint(self):
        return example_api

    def handle_postback(self, messaging_api, event, user_id: str, postback_data: str, reply_token: str):
        if postback_data.startswith("delete_example:"):
            item_id = int(postback_data.split(":", 1)[1])
            if db.delete_example_item(user_id, item_id):
                self.reply_text(messaging_api, reply_token, f"已刪除範例資料 #{item_id}。")
            else:
                self.reply_text(messaging_api, reply_token, f"找不到範例資料 #{item_id}。")

    def handle_message(self, messaging_api, event, user_id: str, text: str, reply_token: str):
        text = text.strip()
        state = self.get_user_state(user_id)

        if state:
            if text.lower() == "取消":
                self.cancel_state(messaging_api, reply_token, user_id)
                return
            self._handle_stateful_message(messaging_api, user_id, state, text, reply_token)
            return

        text_lower = text.lower()
        if text_lower in ["help", "幫助", "說明"]:
            self.reply_flex(
                messaging_api,
                reply_token,
                create_example_help_flex(),
                alt_text="範例模組說明",
                quick_reply=get_example_quick_reply(),
            )
            return

        if text_lower == "ping":
            self.reply_text(messaging_api, reply_token, "pong 🧩 範例模組運行中")
            return

        if text == "新增":
            self.begin_state(user_id, action="add_item", stage="awaiting_title")
            self.reply_text(
                messaging_api,
                reply_token,
                "請輸入標題：",
                quick_reply=get_example_quick_reply(),
            )
            return

        if text_lower in ["list", "清單", "列表"]:
            items = db.list_example_items(user_id)
            if not items:
                self.reply_text(
                    messaging_api,
                    reply_token,
                    "目前沒有範例資料。",
                    quick_reply=get_example_quick_reply(),
                )
                return
            lines = [f"#{item.id} {item.title}" for item in items]
            self.reply_text(
                messaging_api,
                reply_token,
                "\n".join(lines),
                quick_reply=get_example_quick_reply(),
            )
            return

        self.reply_text(
            messaging_api,
            reply_token,
            "範例模組已啟用。輸入 help 查看指令。",
            quick_reply=get_example_quick_reply(),
        )

    def _handle_stateful_message(self, messaging_api, user_id, state, text, reply_token):
        stage = state.get("stage")
        data = state.get("data", {})

        if stage == "awaiting_title":
            data["title"] = text
            state["data"] = data
            state["stage"] = "awaiting_note"
            self.update_state(user_id, state)
            self.reply_text(
                messaging_api,
                reply_token,
                "請輸入備註（可直接輸入無）：",
                quick_reply=get_example_quick_reply(),
            )
            return

        if stage == "awaiting_note":
            note = "" if text in ["無", "none"] else text
            item_id = db.add_example_item(user_id, data["title"], note)
            self.clear_state(user_id)
            self.reply_text(
                messaging_api,
                reply_token,
                f"已新增範例資料 #{item_id}：{data['title']}",
                quick_reply=get_example_quick_reply(),
            )
