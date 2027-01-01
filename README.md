<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/dotrix-dark.gif">
  <img src="docs/dotrix-light.gif" alt="The word Dotrix opening out of a flat line of dots, then closing again" width="450">
</picture>

# Dotrix

A typeface made of dots. Any text can fold into a line and open again.

It is a normal font first: install it, type with it, and it stays still. The fold is built into the font file, so when you want it, it takes a few lines of CSS and no JavaScript. It is built on [Geist Pixel](https://github.com/vercel/geist-font) Circle and weighs 64 KB.

**[See it](https://dotrix-font.vercel.app)**: speak and watch the dots turn into your words.

## Speak into it

The front page records you, shows the sound as dots and forms your words in Dotrix as you speak.
After you stop, tap a wrong word to retype it, or record again.
It uses the browser's own speech recognition (Chrome, Edge, Safari), so there is no server and no model.
The browser may send the audio to its maker. A word is marked to check when the recogniser offers another reading of it, which is only a hint.

## Use it

Copy `fonts/Dotrix.woff2` and `dotrix.css` into your project, then:

```html
<link rel="stylesheet" href="dotrix.css">

<p class="dotrix">Just text</p>                 <!-- a typeface, nothing moves -->
<p class="dotrix-fold">A finished thought</p>   <!-- add the class "folded" to close it into a line -->
<h1 class="dotrix-open">Hello</h1>              <!-- opens out of a line, once -->
<p class="dotrix-loading">Searching the web...</p>  <!-- moves, because of the three dots -->
<p class="dotrix-loading">Done</p>              <!-- same class, stays still -->
```

## Folding

A folded sentence is a line exactly as wide as the sentence, so nothing around it shifts sideways. That makes it a good closed state for things people may want to open again, like the steps an AI took. Shrink `line-height` with it and a list of thoughts becomes a small stack of lines:

```css
.thought {
  font: 14px/1.7 "Dotrix";
  font-feature-settings: "ss20" 1;
  font-variation-settings: "LINE" 0;
  transition: font-variation-settings .5s steps(11), line-height .5s steps(11);
}
.thought.folded {
  font-variation-settings: "LINE" 100;
  line-height: .5;
}
```

Folded text is still text to a screen reader. If folding means "closed" in your design, say so: put `aria-expanded` on the button and `aria-hidden` on what it closes.

## Small sizes

Dots thinner than a pixel turn text grey. So below 48px the dots start to close up, and by 14px every stroke is solid. This is a standard optical size axis (`opsz`), which browsers set by themselves.

Contrast on screen, measured in Chrome on a standard display:

| Size | Black text, dots apart | Black text, now | Grey text (`#666`), dots apart | Grey text, now |
| --- | --- | --- | --- | --- |
| 12px | 5.8 | 13.3 | 2.9 | 4.5 |
| 14px | 5.3 | 15.8 | 2.8 | 4.9 |
| 16px | 5.0 | 17.1 | 2.7 | 5.1 |
| 20px | 4.7 | 19.4 | 2.6 | 5.7 |

To keep separate dots at every size, use `font-optical-sizing: none`.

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

No. Still text costs nothing. In Chrome, 200 loading lines at once stayed above 55 frames a second on a two-core machine with no graphics card. Two habits keep it that way:

- Animate text that is loading or arriving, not everything on the page.
- For the lightest result, size it so a dot is a whole number of pixels: `font-size` = pixels per dot ÷ 0.038. That also keeps the dots crisp.

## Good to know

- Terminals can't animate fonts, so Dotrix only moves in a browser.
- Every letter, number and symbol in the font moves, Latin only. Combining accents typed as separate characters stay still, and other scripts fall back to another font.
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
