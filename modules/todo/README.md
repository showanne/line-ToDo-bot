# 📝 Todo Module README

這個模組是本專案的原生待辦事項管理核心，主要負責 LINE 對話式待辦輸入、分類管理、標籤與地點整理，以及強化版的 Flex Message 互動。

## 1. 模組定位

`todo` 模組提供：

- 待辦事項新增、完成、刪除、復原
- 主分類 / 子分類 / 標籤 / 地點管理
- 多筆快速新增語法
- 可瀏覽的 Flex Message 卡片與快速按鈕導覽
- 對外 REST API 供看板與其他服務查詢

## 2. 核心功能

### 2.1 待辦資料模型

模組透過 `db.add_item()`、`db.update_item()` 與 `db.list_items()` 等 CRUD 流程，管理每個使用者的待辦資料。

### 2.2 分類與標籤系統

支援：

- 主分類
- 子分類
- 標籤（`#`）
- 地點（`@`）

### 2.3 快速指令

常見範例：

```text
閱讀清單 + 耽美 + 銀翼獵手 #待買
追劇清單 + 言情 ++ 偷偷藏不住 @優酷, 難哄 @Netflix #必看
list
cat
subcat
help
```

## 3. 主要 API

- `GET /api/data`：取得指定使用者待辦資料
- `GET /api/users`：取得所有使用者
- `POST /api/items/add`：新增待辦事項
- `POST /api/items/edit`：編輯待辦事項
- `POST /api/items/delete`：刪除待辦事項
- `POST /api/items/restore`：復原待辦事項
- `POST /api/items/complete`：標記完成
- `POST /api/items/incomplete`：標記未完成

## 4. 設計重點

- 以分類路徑為導覽核心（例如 `主分類/子分類`）
- 讓使用者在 LINE 對話中即可完成 CRUD
- 使用 Flex Message 提升操作效率與互動體驗
- 將資料與視覺化看板、API 端點分層處理

## 5. 後續優化方向

- 新增更細的待辦優先級與提醒
- 與投資模組做跨模組分析（例如「工作與投資」混合視角）
- 擴充更多 LINE Quick Reply 情境

## 6. 共用設計基準參考

Todo 是高資訊密度管理頁的參考實作；共用規範與其他模組應用方式請見
[modules/shared/README.md](../shared/README.md)。

### Dashboard

- Dashboard 色彩、字體、間距、圓角、焦點與狀態 token 集中於
  `static/dashboard-design-tokens.css`；Todo 以橘色作模組識別。
- Todo 專屬的分類側欄、狀態分頁、卡片／表格切換、篩選、CRUD 與 30 秒
  自動更新，不要求其他模組照搬。
- 小螢幕時側欄與內容改為垂直排列，內容區允許橫向捲動，並保留鍵盤焦點提示。

### Flex Message

- 一般待辦清單每卡最多 3 筆，每次最多 9 張內容卡，下一頁使用第 10 張導覽卡；
  分頁游標每次遞增 9。
- 標籤／地點緊湊索引每卡最多 20 個項目，仍使用 9 張內容卡加 1 張導覽卡。
- 多筆操作結果最多逐筆顯示 9 張，額外筆數以摘要卡說明。
- 導覽由共用 2 欄 helper 組成；主要操作優先，刪除／失敗／復原依語意使用
  紅／綠等狀態色，不用模組主色取代狀態色。
