<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/dotrix-dark.gif">
  <img src="docs/dotrix-light.gif" alt="The word Dotrix opening out of a flat line of dots, then closing again" width="450">
</picture>

# Dotrix

Dot matrix, but it moves.

Dotrix is a font whose letters open out of a line of dots, up and down at once. The motion is inside the font file, so it needs a few lines of CSS and no JavaScript. It is built on [Geist Pixel](https://github.com/vercel/geist-font) Circle and weighs 53 KB.

## Use it

Copy `fonts/Dotrix.woff2` and `dotrix.css` into your project, then:

```html
<link rel="stylesheet" href="dotrix.css">

<h1 class="dotrix-open">Hello</h1>              <!-- opens out of a line, once -->
<p class="dotrix-loading">Searching the web...</p>  <!-- moves, because of the three dots -->
<p class="dotrix-loading">Done</p>              <!-- same class, stays still -->
```

To see it running, open `index.html`.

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
| `font-feature-settings: "ss20" 1` | lets any text move, in its own colour, without `...` |

Animate with `steps(11)`. The letters are 11 rows of dots away from the line, so each step is exactly one row.

## Good to know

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
