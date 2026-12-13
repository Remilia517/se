import {
  validateTask,
  filterTasks,
  getTaskStats,
  toCSV,
  jsonResponse
} from "../src/index.js";

const tasks = [
  { title: "完成 HW10", course: "軟體工程", priority: "高", status: "進行中", due_date: "2026-12-18" },
  { title: "整理 README", course: "軟體工程", priority: "中", status: "待處理", due_date: "2026-12-20" }
];

console.log("第一筆任務驗證：", validateTask(tasks[0]));
console.log("進行中任務：", filterTasks(tasks, { status: "進行中" }));
console.log("任務統計：", getTaskStats(tasks));
console.log("CSV：\n" + toCSV([["任務", "狀態"], ...tasks.map((task) => [task.title, task.status])]));

const response = jsonResponse({ success: true, count: tasks.length });
console.log("JSON Response 狀態：", response.status);
console.log("JSON Response 內容：", await response.json());
