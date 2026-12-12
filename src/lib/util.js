// Small helpers: Title Case, safe inline markup, link attributes.
const SMALL = new Set('a an the and or but nor as at by for in of on to is are vs via'.split(' '));

export function titleCase(str) {
  const words = String(str).split(' ');
  let first = true;
  const out = words.map((w) => {
    const done = w.split('-').map((part, i, arr) => {
      const m = part.match(/^([^A-Za-z0-9]*)([A-Za-z0-9].*)$/);
      if (!m) return part;
      let [, pre, core] = m;
      const lower = core.toLowerCase();
      const isAcr = /[A-Z]/.test(core.slice(1)) || core === core.toUpperCase() && /[A-Z]/.test(core);
      if (isAcr) return pre + core;
      if (core === 'e' && i > 0 && i < arr.length - 1) return pre + core;
      if (SMALL.has(lower) && !(first && i === 0) && arr.length === 1) return pre + lower;
      return pre + core[0].toUpperCase() + core.slice(1);
    }).join('-');
    first = /[:|?!—–]$/.test(w);
    return done;
  });
  return out.join(' ');
}

export function esc(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

// **bold**, [text](/path/) -> every link opens in a new tab (owner rule 7 Dec 2026)
export function md(s) {
  let t = esc(s);
  t = t.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  t = t.replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, text, href) => `<a href="${href}" target="_blank" rel="noopener">${text}</a>`);
  return t;
}

export const plain = (s) => String(s).replace(/\*\*/g, '').replace(/\[([^\]]+)\]\([^)]+\)/g, '$1');
