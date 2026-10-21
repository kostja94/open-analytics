/** Select a service account without coupling credentials to a particular client. */
import { readFileSync } from 'fs';
import { resolve } from 'path';

export function loadGoogleServiceAccountCredentials(service = 'gsc') {
  const pairs = service === 'ga4'
    ? [['GA4_CLIENT_EMAIL', 'GA4_PRIVATE_KEY'], ['GSC_CLIENT_EMAIL', 'GSC_PRIVATE_KEY']]
    : [['GSC_CLIENT_EMAIL', 'GSC_PRIVATE_KEY'], ['GA4_CLIENT_EMAIL', 'GA4_PRIVATE_KEY']];
  for (const [emailVar, keyVar] of pairs) {
    if (process.env[emailVar] && process.env[keyVar]) {
      return { client_email: process.env[emailVar], private_key: process.env[keyVar].replace(/\\n/g, '\n') };
    }
  }
  const file = process.env.GSC_KEY_FILE || process.env.GOOGLE_SERVICE_ACCOUNT_KEY_FILE
    || process.env.GOOGLE_APPLICATION_CREDENTIALS;
  if (!file) throw new Error('Missing Google service account credentials or an explicit key-file path');
  const parsed = JSON.parse(readFileSync(resolve(file), 'utf8'));
  if (!parsed.client_email || !parsed.private_key) {
    throw new Error('Service-account JSON lacks client_email or private_key');
  }
  return { client_email: parsed.client_email, private_key: parsed.private_key };
}
