# StudyFlow 2.0 — 學生課程與任務管理系統

## 一、專案簡介

StudyFlow 2.0 是一套以學生為主要使用對象的課程與任務管理系統，透過網頁介面協助使用者管理課程作業、任務截止日期及完成進度。

本系統使用 Cloudflare Workers 作為後端執行環境，搭配 Cloudflare D1 資料庫儲存任務資料，並部署至 Cloudflare Workers 網路，讓使用者可以透過瀏覽器使用。

此外，本專案另外開發並發布 `studyflow-utils-kinmen` JavaScript 工具套件至 npm 公開套件庫，將常用的任務處理及資料處理功能獨立封裝，提升程式碼的重複使用性。

## 二、開發動機與目的

學生在日常學習中經常需要同時處理不同課程的作業、報告及考試準備事項。如果缺乏統一的管理工具，容易忘記截止日期或無法掌握任務進度。

本專案希望透過網頁應用程式提供統一的任務管理環境，達成以下目的：

1. 集中管理不同課程的作業與任務。
2. 追蹤任務的完成狀態。
3. 依照優先程度及截止日期安排工作。
4. 透過統計資訊掌握整體學習進度。
5. 使用雲端資料庫保存資料。
6. 將共用功能封裝成公開 JavaScript 套件。

## 三、系統功能

### 1. 任務管理
- 新增任務。
- 編輯任務內容。
- 刪除任務。
- 設定課程名稱。
- 設定任務說明。
- 設定截止日期。
- 設定優先程度及任務狀態。

### 2. 任務搜尋與篩選
- 搜尋任務名稱及課程。
- 依照任務狀態篩選。
- 依照優先程度篩選。

### 3. 學習進度統計
- 顯示全部任務數量。
- 顯示待處理任務數量。
- 顯示進行中任務數量。
- 顯示已完成任務數量。

### 4. 日曆與資料匯出
- 以月曆方式顯示任務截止日期。
- 支援 CSV 格式匯出任務資料。

### 5. 雲端資料庫
使用 Cloudflare D1 儲存任務資料，讓使用者重新開啟網站後仍能讀取已儲存的資料。

## 四、系統架構

本系統採用 Cloudflare Workers 與 D1 的架構。

```text
使用者
  |
  v
網頁前端 HTML / CSS / JavaScript
  |
  v
Cloudflare Workers
  |
  v
REST API
  |
  v
Cloudflare D1 Database
  |
  v
SQLite 資料表
```

另外，獨立開發的 StudyFlow Utils 套件提供可重複使用的 JavaScript 工具函式。

## 五、開發技術

| 技術 | 用途 |
|---|---|
| HTML | 網頁結構 |
| CSS | 網頁樣式與排版 |
| JavaScript | 前端及後端程式 |
| Node.js | 開發環境 |
| npm | 套件管理與發布 |
| Cloudflare Workers | 雲端後端執行環境 |
| Cloudflare D1 | 雲端資料庫 |
| SQLite | 資料庫管理 |
| Wrangler | Cloudflare 部署工具 |
| Vitest | 自動化測試 |

## 六、專案資料夾結構

```text
hw/
├── hw9/
│   └── studyflow-cloudflare/
│       ├── public/
│       ├── src/
│       │   └── index.js
│       ├── test/
│       ├── package.json
│       ├── wrangler.jsonc
│       └── schema.sql
│
└── hw10/
    └── studyflow-utils/
        ├── src/
        │   ├── index.js
        │   ├── response.js
        │   ├── csv.js
        │   ├── task.js
        │   └── html.js
        ├── test/
        ├── examples/
        ├── package.json
        ├── README.md
        └── LICENSE
```

## 七、資料庫設計

使用 Cloudflare D1 儲存任務資料。

主要資料表：`tasks`

| 欄位 | 資料型態 | 說明 |
|---|---|---|
| id | INTEGER | 任務編號 |
| title | TEXT | 任務名稱 |
| course | TEXT | 課程名稱 |
| description | TEXT | 任務說明 |
| due_date | TEXT | 截止日期 |
| priority | TEXT | 優先程度 |
| status | TEXT | 任務狀態 |
| created_at | TEXT | 建立時間 |
| updated_at | TEXT | 更新時間 |

## 八、API 功能

| HTTP 方法 | API 路徑 | 功能 |
|---|---|---|
| GET | /api/health | 系統健康檢查 |
| GET | /api/tasks | 取得所有任務 |
| POST | /api/tasks | 新增任務 |
| PUT | /api/tasks/:id | 編輯任務 |
| PATCH | /api/tasks/:id | 更新任務狀態或優先程度 |
| DELETE | /api/tasks/:id | 刪除任務 |
| GET | /api/export.csv | 匯出 CSV |

## 九、StudyFlow Utils 公開套件

為了提升程式碼的重複使用性，另外開發 JavaScript 工具套件：

**套件名稱：** `studyflow-utils-kinmen`

**版本：** 1.0.0

**npm 公開網址：**

https://www.npmjs.com/package/studyflow-utils-kinmen

### 安裝方式

```bash
npm install studyflow-utils-kinmen
```

### 提供的功能

| 函式 | 功能 |
|---|---|
| jsonResponse() | 建立 JSON Response |
| csvCell() | CSV 欄位處理 |
| toCSV() | CSV 匯出 |
| validateTask() | 任務資料驗證 |
| filterTasks() | 任務篩選 |
| getTaskStats() | 任務統計 |
| escapeHtml() | HTML 特殊字元處理 |

### 使用範例

```javascript
import {
  validatePriority,
  validateStatus,
  validateDate
} from "studyflow-utils-kinmen";

console.log(validatePriority("高"));
console.log(validateStatus("已完成"));
console.log(validateDate("2026-12-14"));
```

## 十、安裝與執行

### 1. 安裝 Node.js

需要先安裝 Node.js 與 npm。

### 2. 安裝專案依賴

```bash
npm install
```

### 3. 啟動本機開發環境

```bash
npm run dev
```

### 4. 執行測試

```bash
npm test
```

### 5. 部署至 Cloudflare

```bash
npx wrangler deploy
```

部署前需要完成 Cloudflare 登入及 D1 資料庫設定。

## 十一、測試與驗證

本專案使用 Vitest 進行網站相關測試，並使用 Node.js 內建測試工具測試公開套件。

測試項目包括：

- 任務資料驗證。
- 任務狀態及優先程度驗證。
- 日期格式驗證。
- CSV 資料處理。
- HTML 特殊字元處理。
- 任務統計及篩選。

公開套件已完成 npm 發布，並應透過獨立專案安裝測試確認其可用性。

## 十二、Cloudflare 部署成果

正式部署平台：Cloudflare Workers

網站網址：

https://studyflow-cloudflare.wer77788901.workers.dev

健康檢查 API：

https://studyflow-cloudflare.wer77788901.workers.dev/api/health

## 十三、未來改進方向

1. 加入 LLM API，讓使用者透過自然語言建立及管理任務。
2. 開發 AI Agent，自動分析任務並提供學習安排建議。
3. 加入任務提醒及通知功能。
4. 改善使用者介面及手機版操作體驗。
5. 增加使用者帳號與個人化資料管理。
6. 持續擴充 StudyFlow Utils 的工具功能。

## 十四、開發者與授權

開發者：Remilia

專案用途：現代軟體工程課程期末專題

StudyFlow Utils 使用 MIT License。

---

**Project: StudyFlow 2.0 — Student Task Management System**
