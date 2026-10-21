/** GA4 Data API rows use an implicit dateRange dimension, not paired metric columns. */

export function parseDualPeriodRows(response, dimensions, metrics) {
  const headers = (response.dimensionHeaders || []).map((header) => header.name);
  const rangeIndex = headers.indexOf('dateRange');
  if (rangeIndex < 0) throw new Error('GA4 response lacks the implicit dateRange dimension');
  const dimensionIndices = dimensions.map((name) => {
    const index = headers.indexOf(name);
    if (index < 0) throw new Error(`GA4 response lacks dimension ${name}`);
    return index;
  });
  const metricHeaders = (response.metricHeaders || []).map((header) => header.name);
  const metricIndices = metrics.map((name) => {
    const index = metricHeaders.indexOf(name);
    if (index < 0) throw new Error(`GA4 response lacks metric ${name}`);
    return index;
  });

  const byKey = new Map();
  for (const row of response.rows || []) {
    const range = row.dimensionValues?.[rangeIndex]?.value;
    const period = range === 'current' || range === 'date_range_0' ? 'current'
      : range === 'previous' || range === 'date_range_1' ? 'previous' : null;
    if (!period) throw new Error(`Unexpected GA4 dateRange: ${range}`);
    const values = dimensionIndices.map((index) => row.dimensionValues?.[index]?.value ?? '');
    const key = JSON.stringify(values);
    if (!byKey.has(key)) {
      byKey.set(key, {
        dimensions: Object.fromEntries(dimensions.map((name, index) => [name, values[index]])),
        metrics: { current: {}, previous: {} },
        periodPresentCurrent: false,
        periodPresentPrevious: false,
      });
    }
    const entry = byKey.get(key);
    if (entry[`periodPresent${period === 'current' ? 'Current' : 'Previous'}`]) {
      throw new Error(`Duplicate GA4 row for ${key} in ${period}`);
    }
    entry[`periodPresent${period === 'current' ? 'Current' : 'Previous'}`] = true;
    for (let index = 0; index < metrics.length; index += 1) {
      const raw = row.metricValues?.[metricIndices[index]]?.value;
      const value = Number(raw);
      if (raw == null || raw === '' || !Number.isFinite(value)) {
        throw new Error(`Invalid GA4 metric ${metrics[index]} in ${period}: ${raw}`);
      }
      entry.metrics[period][metrics[index]] = value;
    }
  }
  for (const entry of byKey.values()) {
    for (const period of ['current', 'previous']) {
      for (const name of metrics) {
        if (!(name in entry.metrics[period])) entry.metrics[period][name] = null;
      }
    }
  }
  return [...byKey.values()];
}

export async function runDualPeriodReport(client, propertyId, periods, {
  dimensions, metrics, dimensionFilter, limit = 250000,
}) {
  const request = {
    property: `properties/${propertyId}`,
    dateRanges: [
      { startDate: periods.current.start, endDate: periods.current.end, name: 'current' },
      { startDate: periods.previous.start, endDate: periods.previous.end, name: 'previous' },
    ],
    dimensions: dimensions.map((name) => ({ name })),
    metrics: metrics.map((name) => ({ name })),
    limit,
  };
  if (dimensionFilter) request.dimensionFilter = dimensionFilter;
  const [response] = await client.runReport(request);
  const returned = response.rows?.length || 0;
  const expected = Number(response.rowCount ?? returned);
  if (!Number.isFinite(expected) || expected > returned) {
    throw new Error(`GA4 report truncated: ${returned} of ${response.rowCount} rows; narrow scope or paginate before reporting`);
  }
  return { periods, rows: parseDualPeriodRows(response, dimensions, metrics) };
}
