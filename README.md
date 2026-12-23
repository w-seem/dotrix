<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/dotrix-dark.gif">
  <img src="docs/dotrix-light.gif" alt="The word Dotrix opening out of a flat line of dots, then closing again" width="450">
</picture>

# Dotrix

Dot matrix, but it moves.

Dotrix is a font whose letters open out of a line of dots, up and down at once. The motion is inside the font file, so it needs a few lines of CSS and no JavaScript. It is built on [Geist Pixel](https://github.com/vercel/geist-font) Circle and weighs 47 KB.

**[Play with it](https://dotrix-font.vercel.app)**: type your own sentence, change how it moves and copy the code.

## Use it

Copy `fonts/Dotrix.woff2` and `dotrix.css` into your project, then:

```html
<link rel="stylesheet" href="dotrix.css">

<h1 class="dotrix-open">Hello</h1>              <!-- opens out of a line, once -->
<p class="dotrix-loading">Searching the web...</p>  <!-- moves, because of the three dots -->
<p class="dotrix-loading">Done</p>              <!-- same class, stays still -->
```

## Loading text

Type `...` after a phrase and that phrase turns orange and starts to move. Delete a dot and it settles. The font does this by itself, so one class works for every state.

- It reaches back from the dots to the nearest `.` `,` `:` `;` `!` `?` `"` or `=`.
- Writing your own CSS? If you add `letter-spacing`, also set `font-feature-settings: "calt" 1`, or browsers switch this off. `dotrix.css` already does. Spacing also leaves gaps in the line of dots, so 0 looks best.
- To change the orange:

```css
@font-palette-values --mine { font-family: "Dotrix"; override-colors: 0 #06f; }
.dotrix-loading { font-palette: --mine; }
```

## Control it yourself

| Setting | What it does |
| --- | --- |
| `font-variation-settings: "LINE" 0` | the text (default) |
| `font-variation-settings: "LINE" 100` | one flat line of dots |
| `font-variation-settings: "DOTS" 30` to `140` | dot size in percent: 100 just touch, 140 run together |
| `font-variation-settings: "SQRE" 0` to `100` | round dots to square pixels |
| `font-feature-settings: "ss20" 1` | lets any text move, in its own colour, without `...` |

`font-variation-settings` replaces itself, so set every value you use in one go: `"LINE" 0, "DOTS" 70`.

Geist's alternate letters work too, still or moving: `ss01` and `ss02` (a), `ss03` (l), `ss04` (R), `ss05` (I), `ss06` (G) and `ss09` (zero).

Animate with `steps(11)`. The letters are 11 rows of dots away from the line, so each step is exactly one row.

## Will it slow things down?

No. Still text costs nothing. In Chrome, 200 loading lines at once ran at 59 frames a second on a two-core machine with no graphics card. Two habits keep it that way:

- Animate text that is loading or arriving, not everything on the page.
- For the lightest result, size it so a dot is a whole number of pixels: `font-size` = pixels per dot ÷ 0.038. That also keeps the dots crisp.

[Test it on your machine](https://dotrix-font.vercel.app).

## Good to know

- Terminals can't animate fonts, so Dotrix only moves in a browser.
- Basic Latin letters, numbers, punctuation and Western European accents move. The font's other characters display normally but stay still.
- With reduced motion turned on, `dotrix.css` keeps everything still.
- Tested in Chrome. If something looks off in another browser, please open an issue.

## Build it

```sh
pip install -r requirements.txt
python3 src/build.py src/GeistPixel-Circle.ttf fonts/Dotrix
```

## Credits and license

Made by [Waseem Thameem](https://wseem.com). The letters, spacing and kerning are Geist Pixel Circle by Vercel, Andrés Briganti and Guido Ferreyra. Dotrix is not affiliated with or endorsed by Vercel.

Licensed under the [SIL Open Font License 1.1](OFL.txt), the same as Geist. You can use it in anything, including commercial work. You can't sell the font on its own.
