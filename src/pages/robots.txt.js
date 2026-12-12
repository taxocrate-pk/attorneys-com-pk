export function GET() {
  return new Response('User-agent: *\nAllow: /\n\nSitemap: https://attorneys.com.pk/sitemap.xml\n', { headers: { 'Content-Type': 'text/plain' } });
}
