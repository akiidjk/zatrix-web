/**
 * The line artwork of the sign-in screen (`design.artwork` in the application): one outline drawn 32
 * times along a diagonal, each a little brighter. The app draws a Z. The other letters follow it: the
 * same height, the same strokes and only straight lines.
 */
export const layers = 32;
export const height = 206;

type Point = readonly [number, number];
interface Glyph {
  width: number;
  outlines: readonly (readonly Point[])[];
}

const Z: Glyph = {
  width: 214,
  outlines: [[[0, 0], [214, 0], [214, 39], [78, 164], [214, 164], [214, 206], [0, 206], [0, 167], [136, 42], [0, 42]]],
};
const A: Glyph = {
  width: 232,
  outlines: [
    [[91, 0], [141, 0], [232, 206], [186, 206], [168, 166], [64, 166], [46, 206], [0, 206]],
    [[116, 50], [149, 125], [83, 125]],
  ],
};
const T: Glyph = {
  width: 200,
  outlines: [[[0, 0], [200, 0], [200, 42], [121, 42], [121, 206], [79, 206], [79, 42], [0, 42]]],
};
const R: Glyph = {
  width: 208,
  outlines: [
    [[0, 0], [204, 0], [204, 128], [154, 128], [208, 206], [157, 206], [103, 128], [42, 128], [42, 206], [0, 206]],
    [[42, 42], [162, 42], [162, 86], [42, 86]],
  ],
};
const I: Glyph = { width: 42, outlines: [[[0, 0], [42, 0], [42, 206], [0, 206]]] };
const X: Glyph = {
  width: 226,
  outlines: [[[0, 0], [53, 0], [113, 73], [173, 0], [226, 0], [139.5, 103], [226, 206], [173, 206], [113, 133], [53, 206], [0, 206], [86.5, 103]]],
};

function draw(glyphs: readonly Glyph[], gaps: readonly number[]) {
  let x = 0;
  let path = '';
  glyphs.forEach((glyph, i) => {
    for (const outline of glyph.outlines) {
      path += 'M' + outline.map(([px, py]) => `${px + x} ${py}`).join('L') + 'Z';
    }
    x += glyph.width + (gaps[i] ?? 0);
  });
  return { path, width: x };
}

export const mark = draw([Z], []);
export const word = draw([Z, A, T, R, I, X], [22, 14, 34, 34, 28]);
