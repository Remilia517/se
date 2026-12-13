/** Escape one value as a CSV cell. */
export function csvCell(value) {
  const text = String(value ?? "");
  return `"${text.replace(/"/g, '""')}"`;
}

/** Convert an array of rows into CSV text. */
export function toCSV(rows, options = {}) {
  if (!Array.isArray(rows)) {
    throw new TypeError("rows must be an array");
  }

  const delimiter = options.delimiter ?? ",";
  const lineEnding = options.lineEnding ?? "\r\n";
  const bom = options.bom === true ? "\uFEFF" : "";

  if (typeof delimiter !== "string" || delimiter.length === 0) {
    throw new TypeError("delimiter must be a non-empty string");
  }

  const lines = rows.map((row) => {
    if (!Array.isArray(row)) {
      throw new TypeError("each row must be an array");
    }
    return row.map(csvCell).join(delimiter);
  });

  return bom + lines.join(lineEnding);
}
