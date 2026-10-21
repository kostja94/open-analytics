/** Two adjacent seven-day windows ending on a Sunday. */
export function getReportPeriods(weekEndOverride) {
  const weekEnd = weekEndOverride ? parseDateOnly(weekEndOverride) : getLastSunday();
  if (weekEndOverride && weekEnd.getDay() !== 0) {
    throw new Error(`REPORT_WEEK_END must be a Sunday: ${weekEndOverride}`);
  }
  const currentEnd = weekEnd;
  const currentStart = addDays(currentEnd, -6);
  const previousEnd = addDays(currentStart, -1);
  const previousStart = addDays(previousEnd, -6);
  return {
    current: { start: formatDate(currentStart), end: formatDate(currentEnd) },
    previous: { start: formatDate(previousStart), end: formatDate(previousEnd) },
    fileSuffix: formatDate(currentEnd),
  };
}

export function parseDateOnly(value) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) throw new Error(`Invalid date: ${value}`);
  const [year, month, day] = value.split('-').map(Number);
  const date = new Date(year, month - 1, day);
  if (formatDate(date) !== value) throw new Error(`Invalid date: ${value}`);
  return date;
}

function getLastSunday(ref = new Date()) {
  const date = new Date(ref.getFullYear(), ref.getMonth(), ref.getDate());
  date.setDate(date.getDate() - (date.getDay() || 7));
  return date;
}

function addDays(date, count) {
  const result = new Date(date);
  result.setDate(result.getDate() + count);
  return result;
}

function formatDate(date) {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}
