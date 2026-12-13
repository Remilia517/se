import test from "node:test";
import assert from "node:assert/strict";
import {
  jsonResponse,
  csvCell,
  toCSV,
  TASK_PRIORITIES,
  TASK_STATUSES,
  validateTask,
  filterTasks,
  getTaskStats,
  escapeHtml
} from "../src/index.js";

test("jsonResponse returns JSON with status and headers", async () => {
  const response = jsonResponse({ ok: true }, 201);
  assert.equal(response.status, 201);
  assert.match(response.headers.get("content-type"), /application\/json/);
  assert.deepEqual(await response.json(), { ok: true });
});

test("csvCell escapes quotes and handles null", () => {
  assert.equal(csvCell('A "quote"'), '"A ""quote"""');
  assert.equal(csvCell(null), '""');
});

test("toCSV converts rows and supports BOM", () => {
  assert.equal(toCSV([["name", "note"], ["Amy", "hello"]]), '"name","note"\r\n"Amy","hello"');
  assert.ok(toCSV([["欄位"]], { bom: true }).startsWith("\uFEFF"));
});

test("task constants match StudyFlow options", () => {
  assert.deepEqual(TASK_PRIORITIES, ["低", "中", "高"]);
  assert.deepEqual(TASK_STATUSES, ["待處理", "進行中", "已完成"]);
});

test("validateTask accepts valid task and rejects invalid values", () => {
  assert.deepEqual(validateTask({ title: "作業", priority: "高", status: "進行中", due_date: "2026-12-18" }), { valid: true, errors: [] });
  assert.equal(validateTask({ title: "  ", priority: "緊急" }).valid, false);
  assert.equal(validateTask({ title: "作業", due_date: "2026-02-30" }).valid, false);
});

test("filterTasks filters by status, priority and query", () => {
  const tasks = [
    { title: "資料庫作業", course: "資料庫", status: "待處理", priority: "高" },
    { title: "英文報告", course: "英文", status: "進行中", priority: "中" }
  ];
  assert.equal(filterTasks(tasks, { status: "待處理" }).length, 1);
  assert.equal(filterTasks(tasks, { priority: "中" }).length, 1);
  assert.equal(filterTasks(tasks, { query: "資料庫" }).length, 1);
});

test("getTaskStats counts tasks", () => {
  const stats = getTaskStats([
    { status: "待處理", priority: "高" },
    { status: "已完成", priority: "中" },
    { status: "已完成", priority: "中" }
  ]);
  assert.equal(stats.total, 3);
  assert.equal(stats.statusCounts["已完成"], 2);
  assert.equal(stats.priorityCounts["中"], 2);
});

test("escapeHtml escapes HTML special characters", () => {
  assert.equal(escapeHtml(`<script title="x">'&</script>`), "&lt;script title=&quot;x&quot;&gt;&#39;&amp;&lt;/script&gt;");
});
