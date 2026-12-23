# Example Module

此模組是新增模組時可複製的基礎範例。

## 模組資訊

- 名稱：`example`
- 顯示名稱：`🧩 範例模組`
- 切換指令：`@範例`、`切換模式:範例`、`mode:example`

## LINE 指令

| 指令 | 行為 |
|---|---|
| `help` | 顯示說明 Flex |
| `ping` | 測試模組回應 |
| `新增` | 啟動標題與備註的兩步驟對話 |
| `list` | 列出目前使用者的範例資料 |
| `取消` | 清除目前對話狀態 |

## REST API

| 方法 | 端點 | 行為 |
|---|---|---|
| GET | `/api/example/items?user_id=<ID>` | 列出資料 |
| POST | `/api/example/items` | 新增資料 |
| DELETE | `/api/example/items/<ID>?user_id=<ID>` | 刪除資料 |

## 最低實作表面

新模組至少應包含：

- 繼承 `BaseModule`
- 實作 `handle_message()` 與 `handle_postback()`
- 提供 `name` 與 `display_name`
- 透過 `core.database.db_session` 存取資料
- 透過使用者 `user_id` 隔離資料
- 提供文字或 Flex 回覆
- 支援模組切換與 state
