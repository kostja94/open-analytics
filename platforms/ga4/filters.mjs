export function regexFilter(fieldName, regex) {
  return { filter: { fieldName, stringFilter: { matchType: 'PARTIAL_REGEXP', value: regex } } };
}

export function exactFilter(fieldName, value) {
  return { filter: { fieldName, stringFilter: { matchType: 'EXACT', value } } };
}

export function withHostnameFilter(hostname, ...filters) {
  const host = { filter: { fieldName: 'hostName', stringFilter: { matchType: 'EXACT', value: hostname, caseSensitive: false } } };
  const expressions = [host, ...filters.filter(Boolean)];
  return expressions.length === 1 ? host : { andGroup: { expressions } };
}
