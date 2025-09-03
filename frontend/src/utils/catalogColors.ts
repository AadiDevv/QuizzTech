import { theme } from '../styles/theme';

export type CatalogType = 'frontend' | 'backend' | 'network' | 'devops';

export const colorForCatalog = (type: CatalogType) =>
  theme.colors.catalog[type];

// Mapping nom de catégorie → type (pour le Quiz)
const FRONT_KEYS = ['HTML','CSS','JavaScript','React','VueJS','Next.js'];
const BACK_KEYS  = ['PHP','Python','nodeJS','Laravel','Django'];
const NET_KEYS   = ['Linux','BASH','Ubuntu','Postgres','MySQL','Apache Kafka'];
const DEVOPS_KEYS= ['Docker','Kubernetes','Terraform','Openshift','cPanel','WordPress'];

export function typeFromCategory(name: string): CatalogType | null {
  const n = name?.toLowerCase();
  if (!n) return null;
  const has = (arr: string[]) => arr.some(k => k.toLowerCase() === n);
  if (has(FRONT_KEYS))  return 'frontend';
  if (has(BACK_KEYS))   return 'backend';
  if (has(NET_KEYS))    return 'network';
  if (has(DEVOPS_KEYS)) return 'devops';
  return null;
}
