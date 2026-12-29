export const repo = 'https://github.com/akiidjk/zatrix';
export const file = (path: string) => `${repo}/blob/main/${path}`;

export const title = 'Zatrix: a native Matrix client written in Zig';
export const description =
  'Zatrix is an open-source Matrix desktop client for Linux, macOS and Windows. Native interface, offline outbox, end-to-end encryption, and no browser engine inside.';

/** The sections of the page, in order. The rail and the palette are made of them. */
export const sections = [
  { id: 'top', label: 'Zatrix', icon: 'home' },
  { id: 'window', label: 'The window', icon: 'panel_right' },
  { id: 'messages', label: 'Messages', icon: 'forum' },
  { id: 'offline', label: 'Offline', icon: 'cloud_off' },
  { id: 'encryption', label: 'Encryption', icon: 'lock' },
  { id: 'themes', label: 'Themes', icon: 'palette' },
  { id: 'principles', label: 'Principles', icon: 'check_circle' },
  { id: 'inside', label: 'Inside', icon: 'spaces' },
  { id: 'start', label: 'Get started', icon: 'code' },
] as const;

export const links = [
  { label: 'Source on GitHub', href: repo },
  { label: 'Capabilities and their limits', href: file('docs/features.md') },
  { label: 'Roadmap', href: file('docs/roadmap.md') },
  { label: 'Architecture', href: file('ARCHITECTURE.md') },
  { label: 'Security', href: file('SECURITY.md') },
  { label: 'Contributing', href: file('CONTRIBUTING.md') },
] as const;

export const themes = ['mono', 'paper', 'cobalt'] as const;

/** What goes before the `#id` of a section: nothing on the home page, its address everywhere else. */
export function home(url: URL) {
  const base = import.meta.env.BASE_URL.replace(/\/?$/, '/');
  return url.pathname === base ? '' : base;
}
