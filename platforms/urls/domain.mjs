export function normalizeDomain(input) {
  if (!input || input === '(not set)') return '';
  const candidate = String(input).trim().toLowerCase();
  try {
    const url = new URL(candidate.includes('://') ? candidate : `https://${candidate}`);
    return url.hostname.replace(/^www\./, '').replace(/\.$/, '');
  } catch {
    return '';
  }
}

export function domainMatches(domain, pattern) {
  const normalized = normalizeDomain(pattern);
  return Boolean(domain && normalized && (domain === normalized || domain.endsWith(`.${normalized}`)));
}
