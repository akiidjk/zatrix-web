/** The theme of the page: what the visitor chose, or what a section shows while it is in view. */
import { themes } from '../data/site';

export type Theme = (typeof themes)[number];
const root = document.documentElement;
const isTheme = (value: unknown): value is Theme => themes.includes(value as Theme);

let own: Theme = isTheme(root.dataset['theme']) ? root.dataset['theme'] : 'mono';
let scene: Theme | null = null;

function apply() {
  const next = scene ?? own;
  if (root.dataset['theme'] === next) return;
  root.dataset['theme'] = next;
  const meta = document.querySelector<HTMLMetaElement>('meta[name="theme-color"]');
  if (meta) meta.content = { mono: '#0a0b0d', paper: '#ffffff', cobalt: '#0c0e15' }[next];
}

export function setTheme(theme: Theme) {
  own = theme;
  try {
    localStorage.setItem('theme', theme);
  } catch {
    // Without storage, the choice holds for this visit.
  }
  apply();
}

/** Shows a theme without choosing it. Null goes back to the choice. */
export function showTheme(theme: Theme | null) {
  scene = theme;
  apply();
}

for (const button of document.querySelectorAll('[data-next-theme]')) {
  button.addEventListener('click', () => {
    const next = themes[(themes.indexOf(scene ?? own) + 1) % themes.length] ?? 'mono';
    scene = null;
    setTheme(next);
  });
}
requestAnimationFrame(() => requestAnimationFrame(() => (root.dataset['ready'] = '')));
