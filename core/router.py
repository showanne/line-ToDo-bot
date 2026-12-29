# core/router.py
import os
from linebot.v3.messaging.models import (
    ReplyMessageRequest,
    TextMessage as V3TextMessage,
    FlexMessage,
    FlexContainer,
    QuickReply,
    QuickReplyItem,
    MessageAction
)
from core import database as core_db
from modules.shared.flex_gallery import (
    FLEX_GALLERY_NOOP_COMMAND,
    build_flex_gallery,
)
from modules.todo.handlers import TodoModule
from modules.investment.handlers import InvestmentModule
from modules.quote.handlers import QuoteModule
from modules.card.handlers import CardModule
from modules.example.handlers import ExampleModule

class MessageRouter:
    """
    生活助理平台門禁分流器 (The Door / Message Router)。
    負責根據使用者的 active_mode 將訊息分派至對應的子模組。
    """
    def __init__(self):
        self.modules = {
            "todo": TodoModule(),
            "investment": InvestmentModule(),
            "quote": QuoteModule(),
            "card": CardModule(),
            "example": ExampleModule()
        }
        # 模組切換指令映射
        self.mode_switches = {
            "@待辦": "todo",
            "切換模式:待辦": "todo",
            "mode:todo": "todo",
            "@投資": "investment",
            "切換模式:投資": "investment",
            "mode:investment": "investment",
            "@看房": "house_viewing",
            "切換模式:看房": "house_viewing",
            "mode:house_viewing": "house_viewing",
            "@日曆": "calendar",
            "切換模式:日曆": "calendar",
            "mode:calendar": "calendar",
            "@佳句": "quote",
            "切換模式:佳句": "quote",
            "mode:quote": "quote",
            "@名片": "card",
            "切換模式:名片": "card",
            "mode:card": "card",
            "@範例": "example",
            "切換模式:範例": "example",
            "mode:example": "example"
        }

    def register_module(self, module):
        self.modules[module.name] = module

    def dispatch_message(self, messaging_api, event, user_id: str, text: str, reply_token: str):
        text_strip = text.strip()

        if text_strip.lower() in ["卡片展示", "展示卡片", "flex demo", "flex gallery"]:
            messages = [
                V3TextMessage(
                    text="以下為各模組的 Flex 卡片展示；卡片內容使用假資料，按鈕不會修改任何資料。"
                )
            ]
            for alt_text, flex_content in build_flex_gallery():
                messages.append(
                    FlexMessage(
                        altText=alt_text,
                        contents=FlexContainer.from_dict(flex_content),
                    )
                )
            messaging_api.reply_message(
                ReplyMessageRequest(
                    replyToken=reply_token,
                    messages=messages,
                )
            )
            return

        if text_strip == FLEX_GALLERY_NOOP_COMMAND:
            messaging_api.reply_message(
                ReplyMessageRequest(
                    replyToken=reply_token,
                    messages=[
                        V3TextMessage(
                            text="這是展示卡片的示意操作，未執行任何資料變更。"
                        )
                    ],
                )
            )
            return

        # 1. 檢查是否為「切換模組」的門禁指令
        if text_strip in self.mode_switches:
            target_mode = self.mode_switches[text_strip]
            core_db.set_user_active_mode(user_id, target_mode)

            mode_names = {
                "todo": "📝 待辦清單",
                "investment": "📈 投資狀態記錄",
                "house_viewing": "🏠 看房預約助手",
                "calendar": "📅 日曆事件機器人",
                "quote": "💬 佳句記錄",
                "card": "👔 個人名片",
                "example": "🧩 範例模組"
            }
            display_name = mode_names.get(target_mode, target_mode)
            msg = f"已切換至【{display_name}】模式！"
            if target_mode not in self.modules:
                msg += "\n(此模組建置中，敬請期待)"

            messaging_api.reply_message(
                ReplyMessageRequest(
                    replyToken=reply_token,
                    messages=[V3TextMessage(text=msg)]
                )
            )
            return

        # 1.5 檢查全域 Dashboard 指令
        if text_strip.lower() in ["dashboard", "看板", "視覺看板", "儀表板"]:
            dashboard_url = os.getenv("DASHBOARD_URL", "http://localhost:5000/dashboard")
            msg = f"📊 個人視覺化看板連結：\n{dashboard_url}"
            messaging_api.reply_message(
                ReplyMessageRequest(
                    replyToken=reply_token,
                    messages=[V3TextMessage(text=msg)]
                )
            )
            return

        # 1.6 檢查全域 模組 切換選單指令
        if text_strip in ["模組", "切換模組", "模組切換", "mode"]:
            active_mode = core_db.get_user_active_mode(user_id)
            mode_names = {
                "todo": "📝 待辦清單",
                "investment": "📈 投資記錄",
                "quote": "💬 佳句記錄",
                "card": "👔 個人名片",
                "example": "🧩 範例模組"
            }
            curr_name = mode_names.get(active_mode, active_mode)
            msg = f"🤖 當前模式：【{curr_name}】\n\n請選擇欲切換的生活助理模組："
            quick_reply = QuickReply(items=[
                QuickReplyItem(action=MessageAction(label="📝 待辦清單", text="@待辦")),
                QuickReplyItem(action=MessageAction(label="📈 投資紀錄", text="@投資")),
                QuickReplyItem(action=MessageAction(label="💬 佳句筆記", text="@佳句")),
                QuickReplyItem(action=MessageAction(label="👔 個人名片", text="@名片")),
                QuickReplyItem(action=MessageAction(label="🧩 範例模組", text="@範例")),
            ])
            messaging_api.reply_message(
                ReplyMessageRequest(
                    replyToken=reply_token,
                    messages=[V3TextMessage(text=msg, quickReply=quick_reply)]
                )
            )
            return

        # 2. 取得使用者當前模式
        active_mode = core_db.get_user_active_mode(user_id)

        # 3. 分派給對應模組處理；若未找到對應模組，預設退回 todo
        module = self.modules.get(active_mode, self.modules.get("todo"))
        if module:
            module.handle_message(messaging_api, event, user_id, text, reply_token)
        else:
            messaging_api.reply_message(
                ReplyMessageRequest(
                    replyToken=reply_token,
                    messages=[V3TextMessage(text="系統異常：找不到當前模式之處理模組。")]
                )
            )

    def dispatch_postback(self, messaging_api, event, user_id: str, postback_data: str, reply_token: str):
        active_mode = core_db.get_user_active_mode(user_id)
        module = self.modules.get(active_mode, self.modules.get("todo"))
        if module:
            module.handle_postback(messaging_api, event, user_id, postback_data, reply_token)
