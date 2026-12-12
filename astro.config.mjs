import { defineConfig } from 'astro/config';

// Static output; directory format + trailing slash.
export default defineConfig({
  site: 'https://attorneys.com.pk',
  trailingSlash: 'always',
  build: { format: 'directory', inlineStylesheets: 'never' },
  compressHTML: true,
});
