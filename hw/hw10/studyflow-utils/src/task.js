export const TASK_PRIORITIES = Object.freeze(["低", "中", "高"]);
export const TASK_STATUSES = Object.freeze(["待處理", "進行中", "已完成"]);

/** Validate the fields used by the StudyFlow task table. */
export function validateTask(task) {
  const errors = [];

  if (!task || typeof task !== "object" || Array.isArray(task)) {
    return { valid: false, errors: ["任務資料必須是物件"] };
  }

  if (typeof task.title !== "string" || task.title.trim() === "") {
    errors.push("任務名稱不可空白");
  }

  if (task.priority != null && !TASK_PRIORITIES.includes(task.priority)) {
    errors.push("優先程度必須是低、中或高");
  }

  if (task.status != null && !TASK_STATUSES.includes(task.status)) {
    errors.push("狀態必須是待處理、進行中或已完成");
  }

  if (task.due_date != null && task.due_date !== "") {
    if (typeof task.due_date !== "string" || !isValidDate(task.due_date)) {
      errors.push("截止日期必須是有效的 YYYY-MM-DD 日期");
    }
  }

  return { valid: errors.length === 0, errors };
}

function isValidDate(value) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
  const date = new Date(`${value}T00:00:00.000Z`);
  return !Number.isNaN(date.getTime()) && date.toISOString().slice(0, 10) === value;
}

/** Filter tasks by status, priority and a case-insensitive text query. */
export function filterTasks(tasks, filters = {}) {
  if (!Array.isArray(tasks)) throw new TypeError("tasks must be an array");

  const { status, priority, query } = filters;
  const normalizedQuery = String(query ?? "").trim().toLocaleLowerCase();

  return tasks.filter((task) => {
    if (status && task.status !== status) return false;
    if (priority && task.priority !== priority) return false;
    if (normalizedQuery) {
      const searchable = [task.title, task.course, task.description]
        .filter((value) => value != null)
        .join(" ")
        .toLocaleLowerCase();
      if (!searchable.includes(normalizedQuery)) return false;
    }
    return true;
  });
}

/** Return total, status counts and priority counts for a task list. */
export function getTaskStats(tasks) {
  if (!Array.isArray(tasks)) throw new TypeError("tasks must be an array");

  const statusCounts = Object.fromEntries(TASK_STATUSES.map((status) => [status, 0]));
  const priorityCounts = Object.fromEntries(TASK_PRIORITIES.map((priority) => [priority, 0]));

  for (const task of tasks) {
    if (Object.hasOwn(statusCounts, task.status)) statusCounts[task.status] += 1;
    if (Object.hasOwn(priorityCounts, task.priority)) priorityCounts[task.priority] += 1;
  }

  return { total: tasks.length, statusCounts, priorityCounts };
}
