# zatrix-web

The website of [Zatrix](https://github.com/akiidjk/zatrix), a native Matrix client written in Zig. One static page, built with [Astro](https://astro.build).

```sh
npm install
npm run dev      # http://localhost:4321/zatrix-web/
npm run check    # types
npm run build    # to dist/
npm run preview  # serves dist/
```

## Where things are

- `src/components`: one file per section of the page, with its text, its styles and its motion.
- `src/styles/tokens.css`: the three themes. The values are those of `src/design.zig` in Zatrix. Plain CSS variables and not Tailwind, because the page changes theme as a whole, the way the app does.
- `src/scripts/motion.ts`: scrolling with Lenis, and the `data-progress`, `data-steps` and `data-reveal` attributes that all motion is built from. It does not run for visitors who ask for reduced motion.
- `src/data/contour.ts`: the outlines of the app's sign-in screen, as SVG.
- `src/data/site.ts`: title, description, sections and links.

What the page says about Zatrix has to agree with its [feature list](https://github.com/akiidjk/zatrix/blob/main/docs/features.md), limits included.

## Address

The build is for `https://akiidjk.github.io/zatrix-web/`. For another place set both variables:

```sh
SITE_URL=https://example.org SITE_BASE=/ npm run build
```

The **Deploy** workflow publishes to GitHub Pages when it is started by hand. Choose GitHub Actions as the source in the settings of the repository first.

## Pictures

All pictures of the app are taken from the app, with invented people on a homeserver that exists only on your computer. To take them again you need Docker, Python with NumPy and Pillow, and a Zatrix built with `zig build -Doptimize=ReleaseSafe -Dcrypto=true -Dmath=true`:

```sh
cd screenshots
export POSTGRES_PASSWORD=$(openssl rand -hex 16) SYNAPSE_PORT=18008
docker compose -p zatrix-shots up -d --wait
python3 art.py img && python3 seed.py img
python3 presence.py &
ZATRIX=~/zatrix/zig-out/bin/zatrix ./shoot.sh mono 0 ada "click:Observing log;live:2"
docker compose -p zatrix-shots down -v
```

Save them as lossless WebP in `src/assets/shots`. `public/og.png` is the top of the page at 1200 × 630.

## License

[AGPL-3.0](LICENSE), like Zatrix.
