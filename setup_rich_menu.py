import os
import sys
from dotenv import load_dotenv
from linebot.v3.messaging import (
    Configuration,
    ApiClient,
    MessagingApi,
    MessagingApiBlob
)
from linebot.v3.messaging.models import (
    RichMenuRequest,
    RichMenuSize,
    RichMenuArea,
    RichMenuBounds,
    MessageAction,
    RichMenuSwitchAction,
    CreateRichMenuAliasRequest,
    UpdateRichMenuAliasRequest,
    RichMenuResponse
)

# Load environment variables
load_dotenv()

CHANNEL_ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")

if not CHANNEL_ACCESS_TOKEN:
    print("Error: LINE_CHANNEL_ACCESS_TOKEN not found in .env")
    sys.exit(1)

def create_universal_rich_menu():
    """建立 Universal 2x3 (3列x2行) 多態通用圖文選單"""
    return RichMenuRequest(
        size=RichMenuSize(width=2500, height=1686),
        selected=True,
        name="Universal Polymorphic Rich Menu (2x3)",
        chat_bar_text="▼ 開啟助理選單",
        areas=[
            # Row 1, Col 1: ➕ 新增 (新增)
            RichMenuArea(
                bounds=RichMenuBounds(x=0, y=0, width=833, height=843),
                action=MessageAction(label="新增", text="新增")
            ),
            # Row 1, Col 2: 📜 清單 (list)
            RichMenuArea(
                bounds=RichMenuBounds(x=833, y=0, width=833, height=843),
                action=MessageAction(label="清單", text="list")
            ),
            # Row 1, Col 3: 📁 總覽 (cat)
            RichMenuArea(
                bounds=RichMenuBounds(x=1666, y=0, width=834, height=843),
                action=MessageAction(label="總覽", text="cat")
            ),
            # Row 2, Col 1: ❓ 說明 (help)
            RichMenuArea(
                bounds=RichMenuBounds(x=0, y=843, width=833, height=843),
                action=MessageAction(label="說明", text="help")
            ),
            # Row 2, Col 2: 🧰 模組切換 (模組)
            RichMenuArea(
                bounds=RichMenuBounds(x=833, y=843, width=833, height=843),
                action=MessageAction(label="模組切換", text="模組")
            ),
            # Row 2, Col 3: 📊 視覺看板 (dashboard)
            RichMenuArea(
                bounds=RichMenuBounds(x=1666, y=843, width=834, height=843),
                action=MessageAction(label="視覺看板", text="dashboard")
            )
        ]
    )

def upsert_rich_menu_alias(messaging_api: MessagingApi, alias_id: str, rich_menu_id: str):
    """建立或更新 Rich Menu Alias"""
    try:
        messaging_api.create_rich_menu_alias(
            CreateRichMenuAliasRequest(
                rich_menu_alias_id=alias_id,
                rich_menu_id=rich_menu_id
            )
        )
        print(f"成功建立 Rich Menu Alias: {alias_id} -> {rich_menu_id}")
    except Exception as create_err:
        try:
            messaging_api.update_rich_menu_alias(
                rich_menu_alias_id=alias_id,
                update_rich_menu_alias_request=UpdateRichMenuAliasRequest(rich_menu_id=rich_menu_id)
            )
            print(f"成功更新 Rich Menu Alias: {alias_id} -> {rich_menu_id}")
        except Exception as update_err:
            print(f"設定 Alias ({alias_id}) 失敗: {create_err} / {update_err}")

def setup_universal_rich_menu():
    configuration = Configuration(access_token=CHANNEL_ACCESS_TOKEN)

    with ApiClient(configuration) as api_client:
        messaging_api = MessagingApi(api_client)
        messaging_api_blob = MessagingApiBlob(api_client)

        print("=" * 60)
        print("開始設定 Universal 3x2 多態通用 Rich Menu...")
        print("=" * 60)

        # 1. 建立 Rich Menu 結構
        try:
            req = create_universal_rich_menu()
            resp: RichMenuResponse = messaging_api.create_rich_menu(rich_menu_request=req)
            rich_menu_id = resp.rich_menu_id
            print(f"[OK] 成功建立 Universal Rich Menu: {rich_menu_id}")
        except Exception as e:
            print(f"[ERROR] 建立 Rich Menu 失敗: {e}")
            return

        # 2. 上傳 Rich Menu 圖片
        print("\n" + "-" * 60)
        print("圖片上傳處理中...")
        print("-" * 60)

        img_path = None
        for candidate in ["rich_menu_opt.jpg", "rich_menu.jpg", "rich_menu_a.png", "rich_menu.png"]:
            if os.path.exists(candidate) and os.path.getsize(candidate) <= 1048576:
                img_path = candidate
                break

        if not img_path:
            img_path = "rich_menu.png"

        if os.path.exists(img_path):
            size_bytes = os.path.getsize(img_path)
            content_type = "image/jpeg" if img_path.lower().endswith((".jpg", ".jpeg")) else "image/png"
            print(f"[INFO] 準備上傳圖片: {img_path} ({size_bytes/1024:.0f}KB, {content_type})")
            if size_bytes > 1048576:
                print(f"[WARNING] 圖片 [{img_path}] 大小超過 1MB 限制！")
            try:
                with open(img_path, 'rb') as f:
                    messaging_api_blob.set_rich_menu_image(
                        rich_menu_id=rich_menu_id,
                        body=f.read(),
                        _headers={'Content-Type': content_type}
                    )
                print(f"[OK] 成功上傳圖片: {img_path}")
            except Exception as e:
                print(f"[ERROR] 上傳圖片失敗: {e}")
        else:
            print(f"[WARNING] 未找到圖片 [{img_path}]，請放置 2500x1686 圖片後重新執行！")

        # 3. 綁定 Alias
        print("\n" + "-" * 60)
        print("綁定 Rich Menu Alias...")
        print("-" * 60)
        upsert_rich_menu_alias(messaging_api, "richmenu-alias-universal", rich_menu_id)

        # 4. 設定為全域預設
        try:
            messaging_api.set_default_rich_menu(rich_menu_id=rich_menu_id)
            print("\n[OK] 成功設定為全域預設 Rich Menu！")
        except Exception as e:
            print(f"[ERROR] 設定預設 Rich Menu 失敗: {e}")

        print("\n" + "=" * 60)
        print("Universal 3x2 Rich Menu 設定完成！")
        print(f" - Rich Menu ID: {rich_menu_id} (Alias: richmenu-alias-universal)")
        print("=" * 60 + "\n")

if __name__ == "__main__":
    setup_universal_rich_menu()

