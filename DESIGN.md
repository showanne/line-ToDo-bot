---
version: alpha
name: Life Assistant Platform
description: Shared visual and interaction standards for the platform dashboards and LINE Flex messages.
colors:
  primary: "#E67E22"
  secondary: "#38BDF8"
  tertiary: "#C084FC"
  dashboard:
    canvas: "#0B0D12"
    sidebar: "rgba(15, 15, 18, 0.95)"
    surface: "#141821"
    surface-raised: "#1A202B"
    text: "#E8EDF5"
    text-muted: "#9AA5B5"
    border: "rgba(255, 255, 255, 0.09)"
    focus: "#00FFF2"
  modules:
    todo: "#E67E22"
    investment: "#38BDF8"
    quote: "#C084FC"
    card: "#34D399"
    example: "#FBBF24"
  semantic:
    success: "#27AE60"
    warning: "#E67E22"
    info: "#3498DB"
    danger: "#E74C3C"
  flex:
    header: "#2F5D50"
    header-alt: "#415C7F"
    quote-accent: "#7651A6"
    primary-action: "#2C6E5F"
    secondary-action: "#64748B"
    danger-action: "#B45309"
    text: "#1F2937"
    text-muted: "#64748B"
    separator: "#E5E7EB"
    todo-accent: "#E67E22"
    status-danger: "#E74C3C"
    tag-background: "#F0EAF7"
    tag-text: "#5B437A"
    filter-background: "#F8FAFC"
    filter-text: "#5D4037"
typography:
  body:
    fontFamily: '"Noto Sans TC", "Microsoft JhengHei", sans-serif'
    fontSize: 16px
    fontWeight: 400
  display:
    fontFamily: '"Chakra Petch", "Noto Sans TC", sans-serif'
    fontWeight: 700
  launcher-title:
    fontFamily: '"Chakra Petch", "Noto Sans TC", sans-serif'
    fontSize: 48px
    fontWeight: 700
  dashboard-title:
    fontFamily: '"Chakra Petch", "Noto Sans TC", sans-serif'
    fontSize: 36px
    fontWeight: 700
  eyebrow:
    fontFamily: '"Noto Sans TC", "Microsoft JhengHei", sans-serif'
    fontSize: 12px
    fontWeight: 700
    letterSpacing: 0.2em
  compact-label:
    fontFamily: '"Noto Sans TC", "Microsoft JhengHei", sans-serif'
    fontSize: 13px
    fontWeight: 400
rounded:
  control: 8px
  todo-card: 12px
  dashboard-card: 13px
  module-card: 16px
  full: 9999px
spacing:
  scale:
    xs: 4px
    sm: 8px
    md: 12px
    lg: 16px
    xl: 24px
  layout:
    page-gutter: 20px
    dashboard-content: 26px
    module-grid-gap: 16px
    launcher-top: 72px
    container-max: 1120px
motion:
  state-change:
    duration: 160ms
    delay: 0ms
    timingFunction: ease
  dashboard-feedback:
    duration: 200ms
    delay: 0ms
    timingFunction: ease
  todo-card-emphasis:
    duration: 500ms
    delay: 0ms
    timingFunction: cubic-bezier(0.4, 0, 0.2, 1)
components:
  dashboard-canvas:
    backgroundColor: "{colors.dashboard.canvas}"
    textColor: "{colors.dashboard.text}"
  dashboard-surface:
    backgroundColor: "{colors.dashboard.surface}"
    textColor: "{colors.dashboard.text}"
    rounded: "{rounded.dashboard-card}"
  dashboard-module-card:
    backgroundColor: "{colors.dashboard.surface}"
    textColor: "{colors.dashboard.text}"
    rounded: "{rounded.module-card}"
    padding: "{spacing.scale.xl}"
  flex-module-header:
    backgroundColor: "{colors.flex.header}"
    textColor: "#FFFFFF"
    padding: 12px
  flex-todo-header:
    backgroundColor: "{colors.flex.todo-accent}"
    textColor: "#FFFFFF"
    padding: 12px
  flex-primary-action:
    backgroundColor: "{colors.flex.primary-action}"
    textColor: "#FFFFFF"
  flex-navigation-divider:
    backgroundColor: "{colors.flex.separator}"
  flex-bubble-header:
    padding: 12px
  flex-button:
    height: sm
  flex-tag-label:
    backgroundColor: "{colors.flex.tag-background}"
    textColor: "{colors.flex.tag-text}"
    rounded: "{rounded.full}"
  flex-filter-chip:
    backgroundColor: "{colors.flex.filter-background}"
    textColor: "{colors.flex.filter-text}"
    rounded: "{rounded.control}"
---

## Overview

本設計系統服務於由多個獨立功能模組組成的 LINE To-Do Bot。整體視覺應清楚、可靠、有效率；Dashboard 使用深色介面與清晰層級，LINE Flex 訊息則配合 LINE 的淺色卡片環境。兩種介面共用模組識別色、狀態語意與資訊層級，但不強求相同的表面樣式。

此文件採用 Google `design.md` 的 YAML token 與 Markdown 規範格式。Token 是跨模組設計依據；CSS 與 Python 實作應與之保持一致。Dashboard token 實作位於 `@static/dashboard-design-tokens.css`，Flex 共用元件與色彩位於 `@modules/shared/flex.py`。

## Colors

Dashboard 使用近黑色畫布、深色表面與高對比文字；各模組只以自己的 accent 色作識別，不以 accent 取代狀態色。Todo 是平台預設主色，其他模組使用各自的色系。

LINE Flex 卡片不套用 Dashboard 的深色表面。卡片內容使用 LINE 可讀的淺色底色，模組色主要用在標題列與主要操作；共用預設標題色為森林綠，Todo 標題列使用橘色。
各模組在 Flex 卡片中使用與 Dashboard 同色相的識別色；需要白字的標題列和按鈕使用較深、對比更足的色階。例如 Quote Dashboard 使用淡紫色識別，Flex 使用深紫色作為標題與主要操作色。

狀態色保持固定語意：成功為綠色、警告為橘色、資訊／完成為藍色、危險／失敗為紅色。Flex 的危險操作按鈕使用深琥珀色，與代表失敗狀態的紅色分開。文字與背景組合須確保足夠對比；不要只靠顏色傳遞狀態。

## Typography

Dashboard 內文優先使用 Noto Sans TC，並以 Microsoft JhengHei 與系統 sans-serif 作後備。Chakra Petch 僅用於 Dashboard 的展示標題；它不應降低中文可讀性。一般標題在窄螢幕可縮小至 CSS 定義的尺寸，不需固定為 token 的最大值。

Flex 使用 LINE Flex 的語意尺寸（例如 `lg`、`md`、`sm`、`xs`），依標題、正文、輔助資訊逐級縮小；不要將 Dashboard 的 CSS 字級直接套用到 Flex。重要內容使用清楚的字重與換行，避免長標題或使用者資料被截斷。

## Layout

Dashboard 由 `/dashboard` 模組入口與各模組獨立頁面組成。入口負責導向，不合併各模組的儀表板內容；獨立頁面共用使用者選擇、載入／錯誤／空狀態和基本頁面骨架，模組保有自己的資料與主要工作流程。

以內容優先的響應式網格排列卡片，避免固定寬度造成手機水平溢出。共用模組入口網格以至少 230px 的卡片寬度自動排欄，窄螢幕時改為單欄；Todo 密集資料可採表格或卡片切換，但需保留手機可操作性。

Flex 清單採「3-9-1」預設：一般每張內容卡最多 3 筆，每次最多 9 張內容卡，另加下一頁導覽卡。Todo 標籤／地點等短項目索引可以每卡最多 20 項，但仍須遵守總頁數上限並提供明確分頁。不可靜默截斷清單。

## Elevation & Depth

Dashboard 以畫布、表面、抬升表面的明度差與細邊框建立層次，不依賴大量陰影。主要卡片與工具列需容易區分；彈窗或浮層可使用較明顯陰影，但不可讓每個元件都呈現相同的浮起效果。

Flex 卡片以標題列、正文、分隔線與 footer 的結構區分層次。背景裝飾不得與文字爭奪注意力。

## Shapes

以圓角建立一致、友善的介面：工具控制項使用小圓角，Dashboard 一般卡片使用標準卡片圓角，模組入口卡片使用較大的圓角。Todo 卡片可保留既有緊湊圓角；同一個頁面中避免任意混用直角與多種圓角。狀態標籤可使用膠囊形，但不應把所有按鈕都做成膠囊。

## Motion & Micro-interaction

互動回饋應短促、克制且可預期。一般 hover、focus 與狀態切換使用短轉場；Todo 看板可保留較緩和的卡片強調效果。優先動畫化 `transform` 與 `opacity`，避免造成版面重新計算的動畫。

新增或調整動畫時必須支援 `prefers-reduced-motion`，並提供清楚的鍵盤 focus 狀態。除非動作本身有意義，不使用持續循環或純裝飾動畫。

## Voice & Content Strategy

- **語氣：** 清楚、冷靜、務實。避免誇張語氣、無必要的驚嘆號與模糊承諾。
- **語言與大小寫：** 面向使用者的主要文案使用繁體中文；英文採 sentence case，名稱與指令大小寫保持一致。
- **術語：** 使用「模組」、「待辦」、「分類」、「標籤」等專案既有名稱，不在不同頁面替同一概念更換稱呼。
- **按鈕與操作：** 使用描述結果的動詞短語，例如「新增待辦」、「儲存變更」、「返回模組入口」，避免只寫「確定」或「送出」。
- **空狀態、載入與錯誤：** 空狀態說明可以做什麼並提供下一步；錯誤狀態應指出失敗項目與可採取的操作，不得以空清單偽裝成功。
- **數字與日期：** 清單數量保持易掃讀；日期使用明確且一致的格式，必要時標示時區，避免使用者誤解時間。

## Components

- **Dashboard 入口卡片：** 展示模組名稱、簡短用途與前往動作。卡片以模組 accent 作識別，並保留 hover、focus-visible 與窄螢幕狀態。
- **Dashboard 頁面骨架：** 各頁提供標題、返回入口、使用者選擇及模組自有內容。使用共用載入、錯誤與空狀態；API 文字以安全的文字方式輸出。
- **Dashboard 資料卡與表格：** 先呈現重要狀態與摘要，再呈現次要細節；操作需有明確標籤，手機上不得依賴 hover 才能使用。
- **Flex 標題列與正文：** 使用共用 bubble/header helper；標題列可帶模組識別色，正文保持可讀並允許長文字換行。
- **Flex 操作與導覽：** 各模組的一般操作與導覽按鈕固定使用 LINE `sm` 高度；按鈕列間距固定 `sm`，導覽與分隔線的距離分別為 `md` 與 `sm`。主要操作使用模組識別色，次要操作使用中性色或語意危險色；同一組導覽以兩欄排列。
- **Flex 選取晶片與標籤：** 可互動的篩選／索引項目使用淺底、描邊、`md` 圓角並保留明確點擊動作；純資訊標籤使用淡色膠囊與 `full` 圓角，不附加 action。標籤不得使用與主要操作相同的實心強調樣式。
- **Flex 卡片間距：** Header padding 為 12px、Body 子項目預設間距為 `md`、Footer 子項目間距為 `sm`。密集清單可為可讀性調整局部內容間距，但應由模組說明特例，不應改變共用按鈕與導覽尺寸。
- **Flex 清單與分頁：** 使用 3-9-1 預設及清楚的下一頁提示；單筆操作結果不可超出既定分頁上限。

共用實作參考：`@static/dashboard-modules.css`、`@modules/shared/flex.py` 與 Todo 範例 `@modules/todo/flex_templates.py`。新增元件應優先擴充共用樣式或 helper，而不是複製一份近似但逐漸分歧的實作。

## Do's and Don'ts

- Do 為每個模組使用專屬 accent，但讓成功、警告、資訊與危險狀態保持一致語意。
- Do 提供空、載入、錯誤與正常資料等明確狀態。
- Do 確保鍵盤可操作、focus 清楚、文字可讀，並在手機尺寸檢查水平溢出。
- Do 保持 LINE Flex 的標題、內容、操作與分頁結構一致。
- Don't 把所有模組 Dashboard 合併成同一個功能頁；共用外殼不代表共用內容。
- Don't 在 Flex 卡片使用 Dashboard 深色表面，或讓模組 accent 覆蓋狀態色。
- Don't 靜默省略清單項目、只用顏色表達狀態，或讓錯誤呈現成成功的空結果。
- Don't 以過多陰影、無目的動畫或不一致圓角增加視覺噪音。
