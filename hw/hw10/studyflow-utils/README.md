# StudyFlow Utils

StudyFlow Utils 是一個零第三方依賴的 JavaScript 工具套件，將 StudyFlow Cloudflare 任務管理系統中使用的 JSON Response 與 CSV 欄位處理概念整理成可重複使用的模組，並加入任務驗證、篩選、統計及 HTML 跳脫功能。

## 功能

| 函式 | 說明 |
|---|---|
| `jsonResponse(data, status, headers)` | 建立 JSON `Response`，可用於 Node.js 與 Cloudflare Workers |
| `csvCell(value)` | 將單一值轉成安全的 CSV 欄位 |
| `toCSV(rows, options)` | 將二維陣列轉成 CSV 字串 |
| `validateTask(task)` | 驗證 StudyFlow 任務資料 |
| `filterTasks(tasks, filters)` | 依狀態、優先程度及關鍵字篩選任務 |
| `getTaskStats(tasks)` | 統計任務總數、狀態及優先程度 |
| `escapeHtml(value)` | 跳脫 HTML 特殊字元 |

## 系統需求

- Node.js 18 或更新版本

## 安裝（本機開發）

```bash
npm install
```

## 執行測試

```bash
npm test
```

## 使用方式

```js
import {
  validateTask,
  filterTasks,
  getTaskStats,
  toCSV,
  jsonResponse,
  escapeHtml
} from "studyflow-utils-kinmen";

const tasks = [
  {
    title: "完成 HW10",
    course: "軟體工程",
    priority: "高",
    status: "進行中",
    due_date: "2026-12-18"
  }
];

console.log(validateTask(tasks[0]));
console.log(filterTasks(tasks, { status: "進行中" }));
console.log(getTaskStats(tasks));
console.log(toCSV([["任務", "狀態"], ["完成 HW10", "進行中"]]));
console.log(escapeHtml("<script>alert('x')</script>"));

const response = jsonResponse({ success: true });
console.log(response.status);
```

## API 說明

### `jsonResponse(data, status = 200, headers = {})`

回傳標準 Web `Response`。預設加入 `Content-Type: application/json; charset=utf-8` 與 `Cache-Control: no-store`。

### `csvCell(value)`

將值轉成 CSV 欄位，並將欄位內的雙引號加倍。`null` 和 `undefined` 會轉成空字串。

### `toCSV(rows, options = {})`

`rows` 必須是二維陣列。可選設定：

- `delimiter`：欄位分隔符號，預設逗號。
- `lineEnding`：換行字元，預設 CRLF。
- `bom`：設為 `true` 時，在檔案開頭加入 UTF-8 BOM，方便部分試算表軟體辨識中文。

### `validateTask(task)`

回傳 `{ valid, errors }`。任務名稱不可空白；優先程度限定為「低／中／高」；狀態限定為「待處理／進行中／已完成」；截止日期可留空，否則必須是有效的 `YYYY-MM-DD` 日期。

### `filterTasks(tasks, filters = {})`

`filters` 可包含 `status`、`priority`、`query`。關鍵字會搜尋任務名稱、課程及說明，不區分大小寫。

### `getTaskStats(tasks)`

回傳 `{ total, statusCounts, priorityCounts }`。

### `escapeHtml(value)`

將 `& < > " '` 轉成 HTML entities。此函式適合處理 HTML 文字或引號屬性內容；不應將其當成 URL 或 JavaScript 程式碼的安全處理器。

## 專案結構

```text
studyflow-utils/
├── src/
│   ├── index.js
│   ├── response.js
│   ├── csv.js
│   ├── task.js
│   └── html.js
├── test/
│   └── index.test.js
├── examples/
│   └── example.js
├── package.json
├── README.md
├── LICENSE
└── .gitignore
```

## 與 HW9 StudyFlow 的關係

HW9 的 Cloudflare Worker 原始程式包含 `json(data, status)` 與 `csvCell(value)` 兩個輔助函式。本套件將這兩項功能整理為可匯出的 `jsonResponse()` 和 `csvCell()`，並擴充 CSV 匯出、任務資料驗證、篩選、統計及 HTML 跳脫功能。套件可獨立測試，不需要連線 Cloudflare D1。

## 發布注意事項

目前 `package.json` 使用的套件名稱是 `studyflow-utils-kinmen`。發布前請先確認 npm 上沒有同名套件；若名稱已被使用，請修改 `package.json` 的 `name` 欄位。發布公開套件前，請先完成測試及 `npm pack --dry-run` 檢查。

## License

MIT
