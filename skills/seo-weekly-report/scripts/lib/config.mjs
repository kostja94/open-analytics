/**
 * Load project-config.yaml from package root config/
 */

import { readFileSync, existsSync } from 'fs';
import { join, dirname } from 'path';
import { fileURLToPath } from 'url';
import { parse as parseYaml } from 'yaml';

const __dirname = dirname(fileURLToPath(import.meta.url));
export const PACKAGE_ROOT = join(__dirname, '..', '..');

export function loadProjectConfig() {
  const path = join(PACKAGE_ROOT, 'config', 'project-config.yaml');
  if (!existsSync(path)) {
    throw new Error('Missing config/project-config.yaml; copy and edit project-config.example.yaml before fetching data');
  }
  return parseYaml(readFileSync(path, 'utf8'));
}

export function configPath(name) {
  return join(PACKAGE_ROOT, 'config', name);
}
