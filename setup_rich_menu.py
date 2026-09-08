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

def create_rich_menu_a():
    """建立 Tab A：待辦核心選單 (Main ToDo Menu)"""
    return RichMenuRequest(
        size=RichMenuSize(width=2500, height=1686),
        selected=True,
        name="ToDo Bot Main Rich Menu (Tab A)",
        chat_bar_text="▼ 開啟待辦選單",
        areas=[
            # Row 1, Col 1: 新增 (add)
            RichMenuArea(
                bounds=RichMenuBounds(x=0, y=0, width=833, height=843),
                action=MessageAction(label="新增", text="新增")
            ),
            # Row 1, Col 2: 清單 (list)
            RichMenuArea(
                bounds=RichMenuBounds(x=833, y=0, width=833, height=843),
                action=MessageAction(label="清單", text="list")
            ),
            # Row 1, Col 3: 分類管理 (cat)
            RichMenuArea(
                bounds=RichMenuBounds(x=1666, y=0, width=834, height=843),
                action=MessageAction(label="分類", text="cat")
            ),
            # Row 2, Col 1: 標籤搜尋 (tags)
            RichMenuArea(
                bounds=RichMenuBounds(x=0, y=843, width=833, height=843),
                action=MessageAction(label="標籤", text="tags")
            ),
            # Row 2, Col 2: 地點搜尋 (places)
            RichMenuArea(
                bounds=RichMenuBounds(x=833, y=843, width=833, height=843),
                action=MessageAction(label="地點", text="places")
            ),
            # Row 2, Col 3: 切換至助理工具箱 (Tab B)
            RichMenuArea(
                bounds=RichMenuBounds(x=1666, y=843, width=834, height=843),
                action=RichMenuSwitchAction(
                    rich_menu_alias_id="richmenu-alias-b",
                    data="action=switch_rich_menu&target=b"
                )
            )
        ]
    )

def create_rich_menu_b():
    """建立 Tab B：生活助理選單 (Assistant Tools Menu)"""
    return RichMenuRequest(
        size=RichMenuSize(width=2500, height=1686),
        selected=False,
        name="ToDo Bot Assistant Menu (Tab B)",
        chat_bar_text="▼ 開啟助理工具箱",
        areas=[
            # Row 1, Col 1: 待辦模式 (@待辦)
            RichMenuArea(
                bounds=RichMenuBounds(x=0, y=0, width=833, height=843),
                action=MessageAction(label="待辦模式", text="@待辦")
            ),
            # Row 1, Col 2: 投資紀錄 (@投資)
            RichMenuArea(
                bounds=RichMenuBounds(x=833, y=0, width=833, height=843),
                action=MessageAction(label="投資紀錄", text="@投資")
            ),
            # Row 1, Col 3: 佳句紀錄 (@佳句)
            RichMenuArea(
                bounds=RichMenuBounds(x=1666, y=0, width=834, height=843),
                action=MessageAction(label="佳句紀錄", text="@佳句")
            ),
            # Row 2, Col 1: 個人名片 (@名片)
            RichMenuArea(
                bounds=RichMenuBounds(x=0, y=843, width=833, height=843),
                action=MessageAction(label="個人名片", text="@名片")
            ),
            # Row 2, Col 2: 視覺看板 (dashboard)
            RichMenuArea(
                bounds=RichMenuBounds(x=833, y=843, width=833, height=843),
                action=MessageAction(label="視覺看板", text="dashboard")
            ),
            # Row 2, Col 3: 切換回待辦選單 (Tab A)
            RichMenuArea(
                bounds=RichMenuBounds(x=1666, y=843, width=834, height=843),
                action=RichMenuSwitchAction(
                    rich_menu_alias_id="richmenu-alias-a",
                    data="action=switch_rich_menu&target=a"
                )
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

def setup_dual_rich_menu():
    configuration = Configuration(access_token=CHANNEL_ACCESS_TOKEN)

    with ApiClient(configuration) as api_client:
        messaging_api = MessagingApi(api_client)
        messaging_api_blob = MessagingApiBlob(api_client)

        print("=" * 60)
        print("開始設定雙頁籤 Rich Menu System...")
        print("=" * 60)

        # 1. 建立 Rich Menu A 與 B 結構
        try:
            req_a = create_rich_menu_a()
            resp_a: RichMenuResponse = messaging_api.create_rich_menu(rich_menu_request=req_a)
            rich_menu_id_a = resp_a.rich_menu_id
            print(f"[OK] 成功建立 Rich Menu A (待辦選單): {rich_menu_id_a}")

            req_b = create_rich_menu_b()
            resp_b: RichMenuResponse = messaging_api.create_rich_menu(rich_menu_request=req_b)
            rich_menu_id_b = resp_b.rich_menu_id
            print(f"[OK] 成功建立 Rich Menu B (助理工具箱): {rich_menu_id_b}")
        except Exception as e:
            print(f"[ERROR] 建立 Rich Menu 失敗: {e}")
            return

        # 2. 上傳 Rich Menu 圖片 (LINE 規定：必須先上傳圖片才能綁定 Alias 與 Default；圖檔上限 1MB)
        print("\n" + "-" * 60)
        print("圖片上傳處理中...")
        print("-" * 60)

        img_a_path = "rich_menu_a.png" if os.path.exists("rich_menu_a.png") else "rich_menu.png"
        img_b_path = "rich_menu_b.png" if os.path.exists("rich_menu_b.png") else img_a_path

        # 檢查 Tab A 檔案大小
        if os.path.exists(img_a_path) and os.path.getsize(img_a_path) > 1048576:
            print(f"[WARNING] 圖片 [{img_a_path}] 大小為 {os.path.getsize(img_a_path)/1024/1024:.2f}MB，超過 LINE 官方 1MB 限制！")

        # 檢查 Tab B 檔案大小，若超過 1MB 且有合規的 A 圖，暫時自動退回 A 圖
        if os.path.exists(img_b_path) and os.path.getsize(img_b_path) > 1048576:
            print(f"[WARNING] 圖片 [{img_b_path}] 大小為 {os.path.getsize(img_b_path)/1024/1024:.2f}MB，超過 LINE 官方 1MB 限制！")
            if img_a_path != img_b_path and os.path.getsize(img_a_path) <= 1048576:
                print(f"[INFO] 為確保部署成功，Tab B 已暫時退回使用合格圖片 [{img_a_path}] ({os.path.getsize(img_a_path)/1024:.0f}KB)。")
                img_b_path = img_a_path

        if os.path.exists(img_a_path):
            try:
                with open(img_a_path, 'rb') as f:
                    messaging_api_blob.set_rich_menu_image(
                        rich_menu_id=rich_menu_id_a,
                        body=f.read(),
                        _headers={'Content-Type': 'image/png'}
                    )
                print(f"[OK] 成功上傳 Tab A 圖片: {img_a_path}")
            except Exception as e:
                print(f"[ERROR] 上傳 Tab A 圖片失敗: {e}")
        else:
            print(f"[WARNING] 未找到圖片 [{img_a_path}]，請放置圖片後重新執行！")

        if os.path.exists(img_b_path):
            try:
                with open(img_b_path, 'rb') as f:
                    messaging_api_blob.set_rich_menu_image(
                        rich_menu_id=rich_menu_id_b,
                        body=f.read(),
                        _headers={'Content-Type': 'image/png'}
                    )
                print(f"[OK] 成功上傳 Tab B 圖片: {img_b_path}")
            except Exception as e:
                print(f"[ERROR] 上傳 Tab B 圖片失敗: {e}")
        else:
            print(f"[WARNING] 未找到圖片 [{img_b_path}]，請放置圖片後重新執行！")

        # 3. 綁定 Alias (richmenu-alias-a / richmenu-alias-b)
        print("\n" + "-" * 60)
        print("綁定 Rich Menu Alias...")
        print("-" * 60)
        upsert_rich_menu_alias(messaging_api, "richmenu-alias-a", rich_menu_id_a)
        upsert_rich_menu_alias(messaging_api, "richmenu-alias-b", rich_menu_id_b)

        # 4. 將 Rich Menu A 設定為全域預設
        try:
            messaging_api.set_default_rich_menu(rich_menu_id=rich_menu_id_a)
            print("\n[OK] 成功將 Tab A 設定為全域預設 Rich Menu！")
        except Exception as e:
            print(f"[ERROR] 設定預設 Rich Menu 失敗: {e}")

        print("\n" + "=" * 60)
        print("雙頁籤 Rich Menu 設定完成！")
        print(f" - Tab A ID: {rich_menu_id_a} (Alias: richmenu-alias-a)")
        print(f" - Tab B ID: {rich_menu_id_b} (Alias: richmenu-alias-b)")
        print("=" * 60 + "\n")

if __name__ == "__main__":
    setup_dual_rich_menu()

