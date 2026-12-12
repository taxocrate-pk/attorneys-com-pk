import { pages, urlOf } from '../lib/pages.js';
import { site } from '../data/site.js';
export function GET() {
  const urls = pages.map((p) => `<url><loc>${site.url}${urlOf(p)}</loc><lastmod>${site.updated}</lastmod></url>`).join('');
  return new Response(`<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${urls}</urlset>`, { headers: { 'Content-Type': 'application/xml' } });
}
