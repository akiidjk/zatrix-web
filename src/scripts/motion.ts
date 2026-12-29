/**
 * All motion that depends on scrolling. Three attributes are the whole interface:
 *
 * - `data-progress`: the element gets `--p`, from 0 when it starts to pass to 1 when it has passed.
 *   A section taller than the window counts while it is pinned, `data-progress="enter"` from when it
 *   comes into view until its middle reaches the middle of the window.
 * - `data-steps="n"` beside it: also `data-step`, the nearest of n stops on the way.
 * - `data-reveal`: gets `data-shown` once, when it comes into view.
 *
 * What it looks like is in the CSS of each component. Without JavaScript or with reduced motion
 * nothing here runs, and the CSS shows everything in its final state.
 */
import Lenis from 'lenis';

const root = document.documentElement;
const reduced = matchMedia('(prefers-reduced-motion: reduce)');

interface Tracked {
  el: HTMLElement;
  enter: boolean;
  steps: number;
  top: number;
  height: number;
  last: number;
}

let tracked: Tracked[] = [];
let lenis: Lenis | undefined;

function measure() {
  const y = scrollY;
  for (const t of tracked) {
    const box = t.el.getBoundingClientRect();
    t.top = box.top + y;
    t.height = box.height;
  }
}

function update() {
  const y = lenis?.animatedScroll ?? scrollY;
  const vh = innerHeight;
  for (const t of tracked) {
    const p = t.enter
      ? (y + vh - t.top) / (vh / 2 + t.height / 2)
      : (y - t.top) / Math.max(1, t.height > vh ? t.height - vh : t.height);
    const value = Math.min(1, Math.max(0, p));
    if (value === t.last) continue;
    t.last = value;
    t.el.style.setProperty('--p', value.toFixed(4));
    if (t.steps > 0) {
      const step = String(Math.round(value * (t.steps - 1)));
      if (t.el.dataset['step'] !== step) {
        t.el.dataset['step'] = step;
        t.el.dispatchEvent(new CustomEvent('step', { detail: Number(step) }));
      }
    }
  }
}

function start() {
  root.dataset['motion'] = 'on';
  tracked = [...document.querySelectorAll<HTMLElement>('[data-progress]')].map((el) => ({
    el,
    enter: el.dataset['progress'] === 'enter',
    steps: Number(el.dataset['steps'] ?? 0),
    top: 0,
    height: 0,
    last: -1,
  }));
  lenis = new Lenis({
    autoRaf: true,
    lerp: 0.11,
    anchors: { offset: 0, duration: 1.2, easing: (t) => 1 - Math.pow(1 - t, 4) },
    // The palette scrolls by itself.
    prevent: (node) => node.closest('dialog') !== null,
  });
  lenis.on('scroll', update);
  measure();
  update();
}

function stop() {
  lenis?.destroy();
  lenis = undefined;
  delete root.dataset['motion'];
  for (const t of tracked) {
    t.el.style.removeProperty('--p');
    delete t.el.dataset['step'];
  }
  tracked = [];
}

const seen = new IntersectionObserver(
  (entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      (entry.target as HTMLElement).dataset['shown'] = '';
      seen.unobserve(entry.target);
    }
  },
  { rootMargin: '0px 0px -12% 0px', threshold: 0.05 },
);
for (const el of document.querySelectorAll('[data-reveal]')) seen.observe(el);

if (!reduced.matches) start();
reduced.addEventListener('change', () => (reduced.matches ? stop() : start()));
// Late fonts and pictures move what is below them.
new ResizeObserver(() => {
  measure();
  update();
}).observe(document.body);

/** Goes to a section, smoothly if the visitor wants that. `offset` is how far into it. */
export function goTo(target: HTMLElement, offset = 0) {
  if (lenis) lenis.scrollTo(target, { offset, duration: 1.2 });
  else target.scrollIntoView();
}
