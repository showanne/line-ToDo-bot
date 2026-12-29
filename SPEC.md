# LIFE ASSISTANT PLATFORM - CURRENT VERSION SPECIFICATION

## 1. 文件目的與版本範圍

本文件整理目前專案的系統規格、模組行為、資料結構與可重用基礎設定。

適用範圍：

- 本文件描述目前已落地的程式行為。
- 未實作、僅規劃或僅存在模式名稱的功能會明確標示為「待建置」。
- 未來新增模組時，應優先沿用本文件的共用基礎與註冊流程。

---

## 2. 系統定位

本專案是以 Python Flask 建置的 LINE Life Assistant Platform。

平台支援：

- 文字訊息與 Postback
- 每位 LINE 使用者獨立的資料與對話模式
- 模組化訊息處理
- SQLAlchemy 資料庫存取
- REST API 與 Web Dashboard
- LINE Flex Message、Quick Reply 與 Rich Menu
- SQLite 本地開發與 PostgreSQL 正式環境
- Alembic 資料庫遷移
- SQL 格式資料匯出／匯入

核心技術：

| 項目 | 技術 |
|---|---|
| Web Framework | Flask |
| Messaging | LINE Bot SDK for Python v3 |
| ORM | SQLAlchemy |
| 資料庫 | SQLite、PostgreSQL |
| Migration | Alembic |
| 排程 | APScheduler |
| 本地 Tunneling | pyngrok |
| 訊息 UI | LINE Flex Message、Quick Reply |

---

## 3. 系統架構

```text
LINE Platform
    |
    | POST /callback
    v
app.py
    |
    +-- WebhookParser
    +-- User identity extraction
    +-- MessageRouter
            |
            +-- TodoModule
            +-- InvestmentModule
            +-- QuoteModule
            +-- CardModule
            |
            v
      SQLAlchemy models
            |
            +-- SQLite
            +-- PostgreSQL

Web Dashboard / REST Client
    |
    +-- Flask API routes
    +-- SQLAlchemy models
```

主要分層：

| 層級 | 職責 |
|---|---|
| Entry / [app.py](D:/Git-Repo-Project/line-ToDo-bot/app.py) | 建立 Flask、初始化資料庫、註冊 Blueprint、接收 LINE Webhook |
| Core | 環境設定、資料庫、路由分派、排程 |
| Module | 每個業務模組的 Handler、Model、API 與 Flex UI |
| Presentation | LINE Flex／Text Message、Rich Menu、Dashboard |

---

## 4. 啟動規格

應用程式啟動時執行：

1. 透過 `load_dotenv()` 載入 `.env`。
2. 驗證 LINE Channel Access Token 與 Channel Secret。
3. 建立 Flask application。
4. 建立 LINE `WebhookParser`。
5. 執行 `init_db()`：
   - 建立 SQLAlchemy metadata 中的資料表。
   - 執行 Alembic 升級至 `head`。
   - 嘗試補齊既有投資資產欄位。
6. 啟動背景排程器。
7. 註冊 Todo 與 Investment Blueprint。
8. 建立 `MessageRouter`。
9. 依環境設定啟動 ngrok。

必要環境變數：

| 變數 | 必要性 | 用途 |
|---|---|---|
| `LINE_CHANNEL_ACCESS_TOKEN` | 必要 | LINE Messaging API |
| `LINE_CHANNEL_SECRET` | 必要 | Webhook簽章驗證 |
| `DATABASE_URL` | 可選 | SQLite 或 PostgreSQL連線字串 |
| `NGROK_AUTHTOKEN` | 開發環境可選 | 啟動 ngrok |
| `APP_ENV` | 可選 | 預設為 `development` |
| `PORT` | 可選 | 預設為 `5000` |
| `DASHBOARD_URL` | 可選 | 回覆 LINE 使用者的看板連結 |

資料庫預設：

- 未設定 `DATABASE_URL`：使用 `sqlite:///todo.db`
- SQLite：設定 `sqlite` 連線字串
- PostgreSQL：會將 `postgres://` 正規化為 `postgresql+psycopg2://`
- PostgreSQL：未指定時會嘗試加入 `sslmode=require`

---

## 5. LINE Webhook 流程

### 5.1 `/callback`

流程：

```text
接收 HTTP POST
    |
讀取 X-Line-Signature 與 request body
    |
WebhookParser.parse()
    |
逐筆處理 LINE Event
    |
取得 user_id、event.type、reply_token
    |
文字訊息 -> router.dispatch_message()
Postback -> router.dispatch_postback()
    |
回傳 HTTP 200 "OK"
```

簽章或解析失敗時回傳 HTTP 400。

目前忽略：

- 無 `user_id` 的事件
- 無 `reply_token` 的事件

文字事件使用 `event.message.text`。
Postback事件使用 `event.postback.data`。

### 5.2 回覆規則

模組通常回傳：

- `TextMessage`
- `FlexMessage`
- `QuickReply`

回覆前應確認：

- state 是否存在
- active mode 是否存在
- target module 是否可用
- 找不到資料時提供明確文字回覆

---

## 6. 模組路由規格

共用路由器位於 [core/router.py](D:/Git-Repo-Project/line-ToDo-bot/core/router.py)。

### 6.1 文字指令分派順序

1. 全域 Flex 卡片展示指令與展示按鈕安全回覆。
2. 模組切換指令。
3. 全域 Dashboard 指令。
4. 模組選單指令。
5. 讀取使用者 `active_mode`。
6. 取得對應 Module。
7. 找不到 Module 時回退至 Todo；若 Todo 不存在則回覆系統錯誤。

### 6.2 模組切換指令

| 顯示模式 | 指令 |
|---|---|
| todo | `@待辦`、`切換模式:待辦`、`mode:todo` |
| investment | `@投資`、`切換模式:投資`、`mode:investment` |
| quote | `@佳句`、`切換模式:佳句`、`mode:quote` |
| card | `@名片`、`切換模式:名片`、`mode:card` |
| house_viewing | `@看房`、`切換模式:看房`、`mode:house_viewing` |
| calendar | `@日曆`、`切換模式:日曆`、`mode:calendar` |

`house_viewing` 與 `calendar` 已可保存為 active mode，但目前沒有對應 Module 實作。

### 6.3 全域指令

| 指令 | 行為 |
|---|---|
| `卡片展示`、`展示卡片`、`flex demo`、`flex gallery` | 以假資料展示各模組 Flex 卡片；示意按鈕不會修改資料 |
| `dashboard`、`看板`、`視覺看板`、`儀表板` | 回傳 DASHBOARD_URL |
| `模組`、`切換模組`、`模組切換`、`mode` | 顯示模式選擇 Quick Reply |

---

## 7. 使用者狀態規格

平台有兩種使用者狀態：

### 7.1 UserContext

資料表：`user_contexts`

| 欄位 | 說明 |
|---|---|
| `user_id` | LINE 使用者唯一識別 |
| `active_mode` | 目前模組模式 |

預設模式：`todo`

未建立 context 時以 `todo` 為預設，不一定立即寫入資料庫。

### 7.2 UserState

資料表：`user_states`

| 欄位 | 說明 |
|---|---|
| `user_id` | LINE 使用者唯一識別 |
| `state_data` | JSON 格式的多步驟流程狀態 |

常見欄位：

- `module`
- `action`
- `stage`
- `data`
- 模組特定識別值，例如 `item_id`、`quote_id`

所有多步驟流程應支援：

- 結束時清除 state
- 使用者輸入取消時清除 state
- 逾時或異常時可由模組自行驗證並清除 state

---

## 8. 模組規格

### 8.1 Todo Module

名稱：`todo`

職責：

- 新增、列出、編輯、完成、刪除與復原待辦事項
- 管理主分類、子分類、標籤與地點
- 支援批次新增與批次管理
- 提供 LINE Flex導覽與 REST API

主要資料表：

- `categories`
- `sub_categories`
- `tags`
- `items`
- `item_sub_categories`
- `item_tags`

主要指令：

| 類別 | 指令 |
|---|---|
| 切換 | `@待辦` |
| 新增 | `新增`、分類新增語法、批次新增語法 |
| 查詢 | `list`、`cat`、`subcat`、`tags`、`places` |
| 完成／刪除／復原 | `完成 <ID>`、`刪除 <ID>`、`復原 <ID>` |
| 編輯 | `編輯 <ID>` |

快捷新增範例：

```text
閱讀清單 + 耽美 + 銀翼獵手 #待買
追劇清單 + 言情 ++ 偷偷藏不住 @優酷, 難哄 @Netflix #必看
```

軟刪除規則：

- 正常：`is_deleted = 0`
- 已刪除：`is_deleted = 1`
- 完成標記只處理未刪除項目

待辦事項必須受 `user_id` 隔離。

### 8.2 Investment Module

名稱：`investment`

職責：

- 記錄投資資產
- 累加買入數量
- 更新現價
- 計算投資成本、市值與損益
- 提供資產清單與總覽

主要資料表：

- `investment_assets`
- `investment_transactions`

主要指令：

| 類別 | 指令 |
|---|---|
| 總覽 | `portfolio`、`總覽`、`投資總覽` |
| 清單 | `資產`、`持股`、`明細` |
| 新增 | `買入`、`新增投資` |
| 明細 | `查看 <代碼>`、`明細 <代碼>` |
| 更新現價 | `更新 <代碼> <現價>` |
| 刪除 | `刪除投資 <ID>` |

逐步新增狀態：

```text
awaiting_symbol -> awaiting_qty_price -> clear state
```

資產數量與單價應為正數。

### 8.3 Quote Module

名稱：`quote`

職責：

- 新增、列表、編輯與刪除佳句
- 記錄內容、來源、說話者與標籤
- 提供 Postback 編輯／刪除操作

主要資料表：

- `quotes`
- `quote_tags`
- `quote_tag_map`

主要指令：

| 類別 | 指令 |
|---|---|
| 清單 | `list`、`列出佳句`、`quotes` |
| 新增 | `新增佳句`、逐步流程、`佳句<...> + ...` |
| 編輯 | `編輯佳句 <ID>` |
| 刪除 | `刪除佳句 <ID>` |
| 總覽 | `count`、`佳句數量` |

內容不可為空。
來源與說話者未填時使用 `未填`。

### 8.4 Card Module

名稱：`card`

職責：

- 建立或更新個人名片
- 顯示名片
- 記錄名片分享紀錄

主要資料表：

- `card_profiles`
- `card_share_logs`

主要指令：

| 類別 | 指令 |
|---|---|
| 顯示 | `list`、`名片`、`我的名片` |
| 編輯 | `新增`、`編輯名片` |
| 分享 | `分享名片 <recipient_user_id>` |
| 總覽／紀錄 | `分享紀錄`、`紀錄` |

逐步編輯順序：

```text
姓名 -> 職稱 -> 公司 -> 電話 -> Email -> 網站 -> 備註
```

未填欄位應正規化為 `未填寫`。

### 8.5 Example Module

名稱：`example`

用途：

- 示範 `BaseModule` 的繼承方式
- 示範多步驟對話 state
- 示範 SQLAlchemy 資料新增、查詢與刪除
- 示範 Flask Blueprint REST API
- 示範文字回覆、Quick Reply 與 Flex Message

切換指令：`@範例`、`切換模式:範例`、`mode:example`

資料表：`example_items`

---

## 9. 模組共用基礎設定

新模組應以以下基礎為最低要求。

### 9.1 共用使用者體驗契約

#### 指令語意

所有模組應遵循一致的指令意圖；可依領域增加別名，但不要改變共同語意。

| 語意 | 建議預設指令 | 規則 |
|---|---|---|
| Help | `help`、`幫助`、`說明`、`指令` | 回傳本模組操作說明 |
| List | `list`、`清單`、`列表` | 回傳本模組主要資料清單 |
| Add | `新增` | 啟動新增或直接建立資料 |
| Edit | `編輯 <ID>` | 編輯指定資料；若不適用可不提供 |
| Delete | `刪除 <ID>` | 刪除指定資料；需回覆結果 |
| Search | `搜尋 <條件>` | 搜尋模組資料；依模組需求提供 |
| Stats | `統計` | 回傳數量或摘要；依模組需求提供 |
| Cancel | `取消` | 中止目前流程並清除模組 state |

參數解析、資料驗證與領域專用指令由模組自行負責。共用 alias 與比對 helper 位於 `modules/shared/commands.py`。

#### LINE 清單與卡片

所有 Flex 卡片應共用 Header、Body、Footer 結構，但欄位與互動由模組擁有：

- Header：置中、可換行、`lg` 標題與 12px 內距；透過 `create_module_bubble` 建立外框。
- Body：重要資料優先、次要欄位降階；長文字可換行，狀態不可只用顏色表示。
- Footer：主要操作在前，導覽在後；每列最多 2 個操作按鈕，導覽最多 2 欄。
- Empty state：說明目前無資料並提供適當下一步；錯誤需明確呈現。
- Carousel：使用 `create_module_carousel` 統一單卡與多卡回應。
- 主題色只作模組識別；狀態色有固定語意，Todo 範例為待處理橘色 `#E67E22`、成功／復原綠色 `#27AE60`、完成藍色 `#3498DB`、刪除／失敗紅色 `#E74C3C`。

長清單預設採「3-9-1」：一般清單每卡最多 3 筆，每次最多 9 張內容卡，額外以 1 張下一頁卡導覽，游標每次增加 9，不可靜默截斷。Todo 標籤／地點等緊湊索引可每卡呈現最多 20 個短項目，但仍受 9 張內容卡加 1 張導覽卡的總頁面規則限制。單筆操作結果最多顯示 9 張明細卡，第 10 張作為未展開筆數摘要。若專用視圖採不同密度，需在模組文件說明原因與分頁方式。

共用 Flex token 與元件位於 `modules/shared/flex.py`；模組可自訂內容與識別色，不可改變共用結構與狀態色意義。

#### Web Dashboard

Dashboard 採「平台入口、模組獨立頁、共用設計系統」：

- `/dashboard` 是模組入口頁，連結至各模組自己的 Dashboard。
- `/dashboard/todo` 保留 Todo 看板及其 CRUD、篩選與自動刷新功能。
- Investment、Quote、Card、Example 分別使用 `/dashboard/investment`、`/dashboard/quote`、`/dashboard/card`、`/dashboard/example`。
- 各頁有獨立內容與主題色；共用使用者選擇、載入／錯誤／空資料呈現及視覺樣式。
- 使用者清單由 `/api/platform/users` 彙整各模組資料來源。
- 模組只經由自己的 Blueprint 提供資料，不直接呼叫其他模組的資料模型。
- 共用色彩、狀態、字體、間距與圓角 token 位於 `static/dashboard-design-tokens.css`；以 `data-theme` 選擇模組主色，狀態色不隨模組主色改變。
- 模組頁須提供返回入口、清楚的標題與使用者選擇；API 值以純文字安全呈現，並保留鍵盤焦點與響應式排版。
- 列表 API 使用 `status` 與 `items`；支援分頁時使用 `page`、`page_size`、`total`。
- Todo 提供互動式管理；目前其他模組頁面提供唯讀摘要與資料檢視，寫入仍使用 LINE 指令或 REST API。

視覺 token、Dashboard 與 Flex 元件設計規範詳見 [DESIGN.md](DESIGN.md)；模組共用體驗契約詳見 [modules/shared/README.md](modules/shared/README.md)。

### 9.2 目錄結構

建議：

```text
modules/
  <module_name>/
    __init__.py
    handlers.py
    models.py
    api.py
    flex_templates.py
    README.md
```

檔案責任：

| 檔案 | 職責 |
|---|---|
| `handlers.py` | 處理文字、Postback、對話 state 與 LINE 回覆 |
| `models.py` | SQLAlchemy Model 與資料 CRUD |
| `api.py` | Flask Blueprint 與 REST API |
| `flex_templates.py` | LINE Flex JSON 建構 |
| `README.md` | 模組指令與規格說明 |

### 9.3 Handler 必須繼承 `BaseModule`

實作介面：

```python
class XxxModule(BaseModule):
    @property
    def name(self) -> str:
        return "xxx"

    @property
    def display_name(self) -> str:
        return "..."

    def handle_message(
        self,
        messaging_api,
        event,
        user_id: str,
        text: str,
        reply_token: str,
    ):
        pass

    def handle_postback(
        self,
        messaging_api,
        event,
        user_id: str,
        postback_data: str,
        reply_token: str,
    ):
        pass
```

Handler 不應直接操作其他模組資料表，應透過本模組的 `models.py` 完成。

`BaseModule` 已提供以下共用方法，供所有新模組使用：

| 方法 | 用途 |
|---|---|
| `get_user_state()` | 取得目前模組的對話 state |
| `begin_state()` | 建立多步驟對話 state |
| `update_state()` | 更新 state |
| `clear_state()` | 清除 state |
| `cancel_state()` | 統一取消並回覆文字 |
| `reply_text()` | 回覆 Text Message |
| `reply_flex()` | 回覆 Flex Message |

### 9.4 Module 命名與介面規範

每個模組至少需提供：

| 項目 | 要求 |
|---|---|
| 模組名稱 | 使用英文小寫唯一識別，例如 `todo`、`investment` |
| 顯示名稱 | 使用 LINE 顯示文字或圖示 |
| 切換指令 | 至少提供一個明確指令與一個全域選單項目 |
| `help` 指令 | 說明該模組可用指令 |
| `ping` 指令 | 建議提供健康回覆 |
| state 行為 | 多步驟流程需要支援取消與清除 |

### 9.5 模型與資料隔離

所有資料都應包含使用者識別欄位：

- 主要欄位：`user_id`
- 使用者所有查詢與更新都必須帶入 `user_id`
- 禁止對使用者資料只依賴固定字串或未驗證的 client-side 識別
- 共用查詢函式應使用 scoped SQLAlchemy session
- 操作完成後應關閉或移除 session

目前通用資料層位於 [core/database.py](D:/Git-Repo-Project/line-ToDo-bot/core/database.py)：

- `Base`
- `engine`
- `db_session`
- `get_or_create()`
- `set_user_state()`
- `get_user_state()`
- `clear_user_state()`
- `get_user_active_mode()`
- `set_user_active_mode()`

模組模型應匯入共用的 `Base` 與 `db_session`，不得自行建立另一套應用層 session。

### 9.6 資料庫 Migration

新增資料表或欄位時：

1. 更新模組 `models.py`。
2. 執行 Alembic autogenerate：

```bash
alembic revision --autogenerate -m "add xxx module"
```

3. 檢查產出的 migration。
4. 確認 upgrade 具備可重複執行或升級安全性。
5. 部署後由 `init_db()` 執行 upgrade。

不要只依賴模組 import 時建立資料表。

### 9.7 REST API Blueprint

建議：

- Blueprint 名稱：`<module>_api`
- URL prefix：使用 `/api/<module>/...`
- 回傳 JSON：
  - 成功：`{"status": "success", ...}`
  - 驗證失敗：HTTP 400
  - 資料不存在：HTTP 404
  - 內部錯誤：HTTP 500

REST API 應包含：

- 使用者資料隔離
- 空值與型別驗證
- try/except 錯誤回覆
- 匯出／匯入端點（如果模組有持久化資料）

新增 API 後應在 [app.py](D:/Git-Repo-Project/line-ToDo-bot/app.py) 註冊 Blueprint：

```python
app.register_blueprint(xxx_api)
```

### 9.8 LINE 回覆共用規則

文字回覆：

```python
ReplyMessageRequest(
    replyToken=reply_token,
    messages=[V3TextMessage(text="...")]
)
```

Flex 回覆：

```python
FlexMessage(
    altText="...",
    contents=FlexContainer.from_dict(flex_content),
)
```

Quick Reply 建議由模組的 `flex_templates.py` 建立或由共用 helper 統一格式。

Postback action 建議使用可解析的前綴：

```text
action_name:value
```

例如：

```text
delete_quote:5
edit_card:
```

### 9.9 共用回覆指令

建議新模組均支援：

| 指令 | 行為 |
|---|---|
| `help` | 顯示模組使用說明 |
| `ping` | 回覆模組運行狀態 |
| `list` | 列出主要資料或總覽 |
| `新增` | 啟動新增流程 |
| `取消` | 清除目前對話 state |

模組可自行支援其他別名，但核心語義應一致。

---

## 10. 新增模組完整流程

新增模組時依序完成：

1. 決定唯一模組名稱與顯示名稱。
2. 建立 `modules/<name>/` 六個基礎檔案。
3. 建立 SQLAlchemy models。
4. 建立 Alembic migration。
5. 實作 `handlers.py`。
6. 實作 `api.py`。
7. 實作 `flex_templates.py`。
8. 在 [core/router.py](D:/Git-Repo-Project/line-ToDo-bot/core/router.py) 註冊模組：
   - 建立實例
   - 加入 `mode_switches`
   - 加入模式選單與顯示名稱
9. 在 [app.py](D:/Git-Repo-Project/line-ToDo-bot/app.py) 註冊 Blueprint。
10. 在 `app.py` 註冊模組 Dashboard 路徑，並新增 `modules/<name>/dashboard.html`；沿用共用樣式與頁面契約。
11. 新增模組 README。
12. 新增核心指令與資料 CRUD 測試。
13. 透過 `/health`、`/callback`、Dashboard 與 API 驗證。

新增模組的最低驗證項目：

- 切換模式後 `active_mode` 正確保存
- 不同使用者資料互不衍生
- 文字與 Postback 都能回覆
- 新增／查詢／更新／刪除可正常運作
- state 流程可取消與重置
- API 回傳符合 HTTP 狀態規格
- Migration 可於乾淨資料庫與既有資料庫升級
- 模組沒有導入其他模組的資料模型

---

## 11. Web Dashboard 規格

Dashboard 入口位於 `/dashboard`，並提供獨立模組頁：

| 路徑 | 頁面 |
|---|---|
| `/dashboard` | 模組入口 |
| `/dashboard/todo` | Todo 看板 |
| `/dashboard/investment` | 投資記錄 |
| `/dashboard/quote` | 佳句筆記 |
| `/dashboard/card` | 個人名片 |
| `/dashboard/example` | 範例模組 |

各模組頁可以使用自己的主題色與資料呈現方式，並共用 `static/dashboard-modules.css`、`static/dashboard-modules.js` 所提供的基本樣式、使用者選擇及載入／錯誤／空狀態處理。

Todo 保留新增、編輯、刪除、復原、完成、分類／標籤／地點篩選及約 30 秒自動刷新。Investment、Quote、Card、Example 目前提供唯讀資料檢視；其新增／編輯／刪除仍使用 LINE 指令或 REST API。

未來模組 Dashboard 需要：

- 在 `app.py` 的白名單路徑表註冊自己的 Dashboard 頁
- 加入使用者篩選參數與 API 摘要端點
- 明確提供讀取、建立、更新與刪除操作
- 不直接存取模組以外的資料庫 session

---

## 12. 資料匯出／匯入規格

資料匯出以 SQL `INSERT` 語句為主。

單模組匯出：

- Todo：`GET /api/todo/export`
- Investment：`GET /api/investment/export`
- Quote：`GET /api/quote/export`
- Card：尚未在核心匯出 API 中完整整合

全域匯出：

- `GET /api/export`

匯入：

- `POST /api/import`
- `POST /api/<module>/import`

匯入規格：

- 僅接受非空文字
- 專注於 `INSERT INTO` 陳述式
- 模組匯出內容應標示區段，例如：
  - `-- TODO MODULE`
  - `-- INVESTMENT MODULE`
  - `-- QUOTE MODULE`
  - `-- CARD MODULE`

新模組若提供匯入／匯出，應加入：

- 模組 export_data_as_sql()
- 模組 import_data_from_sql()
- 全域匯出／匯入分派表
- 使用者資料是否會被匯出或導入的明確規則

---

## 13. 目前已知限制與未完成項目

| 項目 | 現況 |
|---|---|
| Quote API | 已定義 Blueprint，但目前未在 app 啟動時註冊 |
| Card API | 已定義 Blueprint，但目前未在 app 啟動時註冊 |
| 看房模組 | 只有模式切換，沒有實作 Handler |
| 日曆模組 | 只有模式切換，沒有實作 Handler |
| Todo Postback | Handler 保留介面但尚未完整實作 |
| Card export/import | 模組本身有 SQL 函式，但核心匯出尚未納入 |
| Card migration | 部分透過模型 import 時建立 table，不完全依賴 Alembic |
| 測試 | 目前主要有 Card 模型測試 |
| state 逾時 | 目前沒有集中式過期機制 |

這些項目不應被視為目前已完成規格。

---

## 14. 規格維護規範

每次新增或修改模組時，應同步更新：

- 此 SPEC 文件
- 模組 README
- `database_schema.md`
- API endpoint 清單
- 模組切換指令
- Alembic migration
- 測試

本文件是「目前版本規格與新模組共用基礎」；實作差異應先在此文件修正，再進行程式變更。
