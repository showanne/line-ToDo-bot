# modules/base_module.py
from abc import ABC, abstractmethod
from linebot.v3.messaging.models import (
    ReplyMessageRequest,
    TextMessage as V3TextMessage,
    FlexMessage,
    FlexContainer,
)

from core import database as core_db


class BaseModule(ABC):
    """
    所有生活助理子模組的抽象基類。
    """
    @property
    @abstractmethod
    def name(self) -> str:
        """模組唯一識別碼 (例: 'todo', 'house_viewing', 'calendar')"""
        pass

    @property
    @abstractmethod
    def display_name(self) -> str:
        """模組顯示名稱 (例: '📝 待辦事項', '🏠 看房預約', '📅 日曆行程')"""
        pass

    @abstractmethod
    def handle_message(self, messaging_api, event, user_id: str, text: str, reply_token: str):
        """處理使用者發送的文字訊息"""
        pass

    @abstractmethod
    def handle_postback(self, messaging_api, event, user_id: str, postback_data: str, reply_token: str):
        """處理 LINE Postback 事件"""
        pass

    def get_blueprint(self):
        """回傳該模組的 Flask Blueprint (可選)"""
        return None

    def get_user_state(self, user_id: str):
        """取得目前使用者的模組對話狀態。"""
        state = core_db.get_user_state(user_id)
        if state and state.get("module") == self.name:
            return state
        return None

    def begin_state(self, user_id: str, action: str, stage: str, data=None):
        """開始一個模組內的多步驟對話。"""
        core_db.set_user_state(
            user_id,
            {
                "module": self.name,
                "action": action,
                "stage": stage,
                "data": data or {},
            },
        )

    def update_state(self, user_id: str, state: dict):
        core_db.set_user_state(user_id, state)

    def clear_state(self, user_id: str):
        core_db.clear_user_state(user_id)

    def cancel_state(self, messaging_api, reply_token: str, user_id: str):
        """統一處理取消目前對話。"""
        self.clear_state(user_id)
        self.reply_text(messaging_api, reply_token, "操作已取消。")

    def reply_text(self, messaging_api, reply_token: str, text: str, quick_reply=None):
        """回覆純文字訊息。"""
        messaging_api.reply_message(
            ReplyMessageRequest(
                replyToken=reply_token,
                messages=[
                    V3TextMessage(text=text, quickReply=quick_reply)
                ],
            )
        )

    def reply_flex(
        self,
        messaging_api,
        reply_token: str,
        flex_content: dict,
        alt_text: str = "模組通知",
        quick_reply=None,
    ):
        """回覆 LINE Flex Message。"""
        messaging_api.reply_message(
            ReplyMessageRequest(
                replyToken=reply_token,
                messages=[
                    FlexMessage(
                        altText=alt_text,
                        contents=FlexContainer.from_dict(flex_content),
                        quickReply=quick_reply,
                    )
                ],
            )
        )
