import { people } from '../data/site.js';
const mods = import.meta.glob('../data/pages/*.js', { eager: true });
export const pages = Object.values(mods).map((m) => m.default);
export const bySlug = Object.fromEntries(pages.map((p) => [p.slug, p]));
export const hubs = pages.filter((p) => p.type === 'hub');
export const urlOf = (p) => (p.slug === '' ? '/' : `/${p.slug}/`);
export { people };
