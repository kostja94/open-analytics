/** URL-path normalization and ordered, project-owned page classification. */
export function normalizePath(raw) {
  if (!raw || raw === '(not set)') return '';
  let path = String(raw).trim();
  if (/^https?:\/\//i.test(path)) {
    const url = new URL(path);
    path = `${url.pathname}${url.hash}`;
  }
  path = path.split('?')[0];
  if (!path.startsWith('/')) path = `/${path}`;
  if (path !== '/') path = path.replace(/\/+$/, '');
  return path || '/';
}

export function classifyPage(raw, rules, defaultType = 'other') {
  const path = normalizePath(raw);
  if (!path) return { path, pageType: defaultType };
  for (const rule of rules) {
    const exact = rule.exact == null ? [] : Array.isArray(rule.exact) ? rule.exact : [rule.exact];
    const prefix = rule.prefix == null ? [] : Array.isArray(rule.prefix) ? rule.prefix : [rule.prefix];
    const prefixes = rule.prefixes || [];
    const contains = rule.contains || [];
    if (exact.includes(path)
      || prefix.some((value) => path.startsWith(value))
      || prefixes.some((value) => path === value || path.startsWith(`${value}/`))
      || contains.some((value) => path.includes(value))) {
      return { path, pageType: rule.pageType || rule.type };
    }
  }
  return { path, pageType: defaultType };
}
