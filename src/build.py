"""Dotrix: Geist Pixel Circle, with letters that open out of a line of dots.

Letters (glyf)      every glyph, width and kern is Geist Pixel Circle's own. All of its dots are the
                    same shape, so that shape is stored once and every letter points to it.
Motion  (gvar LINE) 0 is the word, 100 is one flat line through its middle. Going 100 to 0
                    the line splits in two and the halves travel apart, one up and one
                    down, each leaving a row of the letter behind at every step.
                    Every row makes one straight move, so there is one delta set per row
                    and no keyframes. Use steps(11): one step is exactly one dot row.
Dots    (gvar DOTS) the size of every dot in percent. 100 just touch, 30 are specks, 140 run together.
        (gvar SQRE) 0 is a round dot, 100 is a square pixel.
Small   (gvar opsz) under 48px the dots start to close up into solid strokes, fully by 14px, because dots
                    thinner than a pixel only turn text grey. Browsers set this axis by themselves.
Logic   (GSUB calt) a phrase followed by "..." swaps to .load glyphs, walking
                    right to left until it meets other punctuation.
Colour  (COLR)      .load glyphs are orange; override with @font-palette-values.
Switch  (GSUB ss20) font-feature-settings: "ss20" 1 lets ANY text crumble and form with
                    LINE, in its own CSS colour, no "..." needed.

usage: python3 src/build.py src/GeistPixel-Circle.ttf fonts/Dotrix
"""
import copy, itertools, sys, unicodedata
from fontTools.ttLib import TTFont, newTable
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables import otTables as ot
from fontTools.varLib import builder
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
from fontTools.ttLib.tables.TupleVariation import TupleVariation

PITCH, R   = 38, 19          # Geist Pixel's grid step and dot radius
LINE       = (7, 8)          # the two dot rows that form the line; letters span rows -4 to 18
REACH      = 11              # rows from the line to the furthest edge, so 11 steps open any letter
ORANGE     = (0xEE/255, 0x88/255, 0x00/255, 1.0)
SMALL, BIG = .3, 1.4            # the ends of the DOTS axis, as a share of the normal dot
ALTS       = ('ss01', 'ss02', 'ss03', 'ss04', 'ss05', 'ss06', 'ss09')   # Geist's alternate letters
TINY, LARGE = 14, 48           # px: solid strokes at TINY and below, separate dots from LARGE up
SOLID      = 1.15                 # how big a dot is at TINY, so strokes hold their weight
VERSION    = '0.120'
COPYRIGHT  = ('Copyright 2026 The Geist Pixel Project Authors (https://github.com/vercel/geistpixel-font.git)\n'
              'Copyright 2026 The Geist Project Authors (https://github.com/vercel/geist-font)\n'
              'Copyright 2026 Waseem Thameem (https://github.com/w-seem/dotrix)')
STOPS      = set('.,:;!?"=')  # punctuation that ends a phrase

q14   = lambda v: round(v*16384)/16384          # axis positions are stored in 1/16384ths
start = lambda n: q14(max(0., 1 - n/REACH))     # a dot n rows from the line starts moving here


def centres(font, name):
    """One (x, y) per dot in a glyph."""
    coords, ends, _ = font['glyf'][name].getCoordinates(font['glyf'])
    out, s = [], 0
    for e in ends:
        xs, ys = zip(*coords[s:e+1]); s = e + 1
        out.append(((min(xs) + max(xs))//2, (min(ys) + max(ys))//2))
    return out


def dot_glyphs():
    """The one dot, and the same dot with no size, which only shows up inside a closed line.
    Each corner is (start, control, end): spread out it is Geist's round dot, pulled together a square."""
    ring = [(-R,0),(-R,R),(0,R),  (0,R),(R,R),(R,0),  (R,0),(R,-R),(0,-R),  (0,-R),(-R,-R),(-R,0)]
    square = [ring[i - i % 3 + 1] for i in range(12)]                    # every corner pulled to its control point
    def glyph(pts):
        pen = TTGlyphPen(None); pen.moveTo(pts[0])
        for i in range(0, 12, 3):
            if i: pen.lineTo(pts[i])
            pen.qCurveTo(pts[i+1], pts[i+2])
        pen.closePath(); return pen.glyph(dropImpliedOnCurves=False)
    axes = {'DOTS': [((-1., -1., 0.), SMALL), ((0., 1., 1.), BIG)], 'SQRE': [((0., 1., 1.), 1)], 'opsz': [((-1., -1., 0.), 1)]}
    line = {'LINE': (start(1), 1., 1.)}
    def look(DOTS=1, SQRE=0, opsz=0):                                    # the dot at one corner of the design space
        size, flat = DOTS*(SOLID if opsz else 1), max(SQRE, opsz)
        return [(size*(x + flat*(a - x)), size*(y + flat*(b - y))) for (x, y), (a, b) in zip(ring, square)]
    def moves(base, always):                                             # what each corner adds to the corners below it
        out, done = [], []
        for n in range(len(axes) + 1):
            for tags in itertools.combinations(axes, n):
                for pick in itertools.product(*(axes[t] for t in tags)):
                    region, want = dict(zip(tags, (r for r, _ in pick))), look(**dict(zip(tags, (v for _, v in pick))))
                    have = [base] + [d for q, d in done if q.items() <= region.items()]
                    add = [(x - sum(h[i][0] for h in have), y - sum(h[i][1] for h in have)) for i, (x, y) in enumerate(want)]
                    done.append((region, add))
                    if any(abs(v) > .5 for p in add for v in p): out.append(TupleVariation({**always, **region}, [(round(x), round(y)) for x, y in add] + [None]*4))
        return out
    none = [(0, 0)]*12
    return {'dot': (glyph(ring), moves(ring, {})), 'dot.gap': (glyph(none), moves(none, line))}


def composite(pts, dot='dot'):
    """A glyph made of references to a single dot glyph, so each dot is one movable thing."""
    if not pts: return TTGlyphPen(None).glyph()
    g = Glyph(); g.numberOfContours = -1; g.components = []
    for i, (x, y) in enumerate(pts):
        c = GlyphComponent(); c.glyphName, c.x, c.y = dot, x, y
        c.flags = 0x0002 | (0x0400 if i == 0 else 0)      # xy offsets, overlaps allowed
        g.components.append(c)
    return g


def unfold(pts, width):
    """Every dot slides straight to the line. Columns the letter leaves empty get spare dots, so
    neighbouring letters join into one unbroken line; at rest a spare hides under a real dot."""
    col, row = (lambda x: round((x - R)/PITCH)), (lambda y: round((y - R)/PITCH))
    side = lambda y: LINE[1] if row(y) >= LINE[1] else LINE[0]
    src, off = list(pts), [(0, R + side(y)*PITCH - y) for _, y in pts]
    have = {(side(y), col(x)) for x, y in pts}
    for ln in LINE:
        for c in range(round(width/PITCH)):
            if (ln, c) in have: continue
            x, y = min(pts, key=lambda p: (abs(col(p[0]) - c), side(p[1]) != ln, abs(row(p[1]) - ln)))
            src.append((x, y)); off.append((R + c*PITCH - x, R + ln*PITCH - y))
    moves = {}
    for i, (dx, dy) in enumerate(off):                    # one row, or one column, per step
        if dy: moves.setdefault(start(abs(dy)/PITCH), {})[i] = (0, dy)
        if dx: moves.setdefault(start(abs(dx)/PITCH), {}).setdefault(i, (0, 0))
        if dx: a = moves[start(abs(dx)/PITCH)]; a[i] = (dx, a[i][1])
    out = []
    for t, dots in sorted(moves.items()):
        out.append(TupleVariation({'LINE': (t, 1., 1.)}, [dots.get(i) for i in range(len(src))] + [None]*4))
    return src, out


def gap(width):
    """The space: dots with no size at rest that switch on for the last step, so words join into
    one line when closed and part cleanly on the first step out."""
    return composite([(R + c*PITCH, R + ln*PITCH) for ln in LINE for c in range(round(width/PITCH))], 'dot.gap')


def extend_kerning(font, twins):
    """Give loading glyphs the kerning of the letters they stand in for."""
    order = {g: i for i, g in enumerate(font.getGlyphOrder())}
    for lk in font['GPOS'].table.LookupList.Lookup:
        for st in lk.SubTable:
            st = getattr(st, 'ExtSubTable', st)
            if not isinstance(st, ot.PairPos): continue
            if st.Format == 1:
                sets = dict(zip(st.Coverage.glyphs, st.PairSet))
                for ps in sets.values():
                    extra = []
                    for r in ps.PairValueRecord:
                        for t in twins.get(r.SecondGlyph, ()):
                            n = copy.deepcopy(r); n.SecondGlyph = t; extra.append(n)
                    ps.PairValueRecord = sorted(ps.PairValueRecord + extra, key=lambda r: order[r.SecondGlyph])
                    ps.PairValueCount = len(ps.PairValueRecord)
                for g in list(sets):
                    for t in twins.get(g, ()): sets[t] = sets[g]
                st.Coverage.glyphs = sorted(sets, key=order.get)
                st.PairSet = [sets[g] for g in st.Coverage.glyphs]; st.PairSetCount = len(st.PairSet)
            else:
                st.Coverage.glyphs = sorted({t for g in st.Coverage.glyphs for t in (g, *twins.get(g, ()))}, key=order.get)
                for cd in (st.ClassDef1.classDefs, st.ClassDef2.classDefs):
                    for g in list(cd):
                        for t in twins.get(g, ()): cd[t] = cd[g]


def append_features(font, fea, *tags):
    """Compile `fea` on its own, then add its lookups after Geist's existing ones."""
    tmp = TTFont(); tmp.setGlyphOrder(font.getGlyphOrder())
    for t in ('head', 'cmap', 'glyf', 'maxp'): tmp[t] = font[t]
    addOpenTypeFeaturesFromString(tmp, fea)
    new, old = tmp['GSUB'].table, font['GSUB'].table
    base = len(old.LookupList.Lookup)
    for lk in new.LookupList.Lookup:
        for st in lk.SubTable:
            recs = list(getattr(st, 'SubstLookupRecord', None) or [])
            for attr in ('ChainSubRuleSet', 'SubRuleSet'):
                for rs in getattr(st, attr, None) or []:
                    for r in (getattr(rs, 'ChainSubRule', None) or getattr(rs, 'SubRule', None) or []) if rs else []:
                        recs += r.SubstLookupRecord
            for r in recs: r.LookupListIndex += base
        old.LookupList.Lookup.append(lk)
    old.LookupList.LookupCount = len(old.LookupList.Lookup)
    recs = old.FeatureList.FeatureRecord
    for tag in tags:
        rec = next(fr for fr in new.FeatureList.FeatureRecord if fr.FeatureTag == tag)
        rec.Feature.LookupListIndex = [i + base for i in rec.Feature.LookupListIndex]
        at = next((i for i, fr in enumerate(recs) if fr.FeatureTag > tag), len(recs))   # keep tags sorted
        recs.insert(at, rec)
        for s in old.ScriptList.ScriptRecord:
            for ls in [s.Script.DefaultLangSys] + [l.LangSys for l in s.Script.LangSysRecord]:
                if ls is None: continue
                ls.FeatureIndex = sorted([i + (i >= at) for i in ls.FeatureIndex] + [at]); ls.FeatureCount = len(ls.FeatureIndex)
                if ls.ReqFeatureIndex != 0xFFFF and ls.ReqFeatureIndex >= at: ls.ReqFeatureIndex += 1
    old.FeatureList.FeatureCount = len(recs)


def steady_widths(font):
    """Say outright that no width ever changes (HVAR, all zero). Without this a browser has to
    work every letter's width out from its moving dots, again and again, on every frame."""
    axes  = [a.axisTag for a in font['fvar'].axes]
    store = builder.buildVarStore(builder.buildVarRegionList([{'LINE': (0, 1, 1)}], axes), [builder.buildVarData([0], [[0]], optimize=False)])
    hvar  = newTable('HVAR'); hvar.table = ot.HVAR(); hvar.table.Version = 0x00010000
    hvar.table.VarStore = store; hvar.table.LsbMap = hvar.table.RsbMap = None
    hvar.table.AdvWidthMap = builder.buildVarIdxMap([0]*len(font.getGlyphOrder()), font.getGlyphOrder())
    font['HVAR'] = hvar


def build(src, out):
    font = TTFont(src); glyf, hmtx, cmap = font['glyf'], font['hmtx'], font.getBestCmap()
    for t in ('fpgm', 'prep', 'cvt '):                    # autohints would nudge still text away from moving text
        if t in font: del font[t]
    dots = {g: centres(font, g) if glyf[g].numberOfContours else [] for g in font.getGlyphOrder()}
    for g, pts in dots.items():
        if pts: glyf.glyphs[g] = composite(pts)

    # letters, numbers, punctuation and symbols; not spaces, controls or combining accents
    chars = [chr(c) for c in sorted(cmap) if unicodedata.category(chr(c))[0] in 'LNPS']
    loads = ['space', cmap[0xA0]] + list(dict.fromkeys(cmap[ord(c)] for c in chars if c not in STOPS))
    loads += [g for g in ('fi', 'fl', 'A_I.liga', 'U_I.liga') if g in glyf.glyphs and g not in loads]

    alt = {}                                              # letters with an alternate move in both forms
    for fr in font['GSUB'].table.FeatureList.FeatureRecord:
        for i in fr.Feature.LookupListIndex if fr.FeatureTag in ALTS else ():
            for st in font['GSUB'].table.LookupList.Lookup[i].SubTable:
                for a, b in getattr(st, 'ExtSubTable', st).mapping.items(): alt.setdefault(a, {})[b] = 1
    loads += [b for g in list(loads) for b in alt.get(g, ()) if b not in loads]

    forms = loads + [g for g in dict.fromkeys(cmap[ord(c)] for c in chars) if g not in loads]      # everything ss20 can move

    order, gvar, twins = list(font.getGlyphOrder()), {}, {}
    def add(name, glyph, width):
        order.append(name); glyf.glyphs[name] = glyph
        glyph.recalcBounds(glyf) if glyph.numberOfContours else None
        hmtx[name] = (width, getattr(glyph, 'xMin', 0) or 0)

    for g, (glyph, moves) in dot_glyphs().items(): add(g, glyph, 0); gvar[g] = moves

    colour = {}
    for g in forms:
        width, pts, t = hmtx[g][0], dots[g], f'{g}.form'
        twins[g] = [t]
        if pts: src_, gvar[t] = unfold(pts, width); add(t, composite(src_), width)
        else:   add(t, gap(width), width)
        if g in loads or g == 'period':                                    # .load is the same moving glyph, painted orange
            ref = composite([(0, 0)])
            ref.components[0].glyphName = t; colour[f'{g}.load'] = [(t, 0)]
            twins[g].append(f'{g}.load'); add(f'{g}.load', ref, width)

    font.setGlyphOrder(order); glyf.glyphOrder = order

    names, twin = ' '.join(loads), '[' + ' '.join(f'{g}.load' for g in loads) + ']'
    fea = '\n'.join(
        ['languagesystem DFLT dflt;'] +
        ['lookup DOT { sub period by period.load; } DOT;'] +
        ['feature calt {', '  lookup SPLIT { sub ellipsis by period period period; } SPLIT;',
         "  lookup DOTS { sub period' lookup DOT period' lookup DOT period' lookup DOT; } DOTS;",
         f"  lookup SPREAD {{ rsub [{names}]' [period.load {twin[1:-1]}] by {twin}; }} SPREAD;", '} calt;'] +
        [f"feature ss20 {{ sub [{' '.join(forms)}] by [{' '.join(g + '.form' for g in forms)}]; }} ss20;"])
    append_features(font, fea, 'calt', 'ss20')
    extend_kerning(font, twins)

    fb = FontBuilder(font=font)
    fb.setupFvar([('LINE', 0, 0, 100, 'Line'), ('DOTS', 100*SMALL, 100, 100*BIG, 'Dot size'), ('SQRE', 0, 0, 100, 'Square'), ('opsz', TINY, LARGE, LARGE, 'Optical size')],
                 [dict(stylename=n, location=dict(LINE=line, DOTS=100, SQRE=square, opsz=LARGE)) for n, line, square in (('Regular', 0, 0), ('Square', 0, 100), ('Line', 100, 0))])
    fb.setupGvar({g: gvar.get(g, []) for g in order})
    steady_widths(font)
    fb.setupCOLR(colour, version=0); fb.setupCPAL([[ORANGE]])
    name = font['name']
    credit = 'Based on Geist Pixel Circle by Vercel, Andrés Briganti and Guido Ferreyra.'
    for i, v in {0: COPYRIGHT, 1: 'Dotrix', 2: 'Regular', 3: f'Dotrix-{VERSION}', 4: 'Dotrix', 5: f'Version {VERSION}',
                 6: 'Dotrix-Regular', 8: 'Waseem Thameem', 9: 'Andrés Briganti (letterforms), Waseem Thameem (motion)', 10: credit,
                 11: 'https://github.com/w-seem/dotrix', 12: 'https://wseem.com'}.items():
        name.removeNames(nameID=i); name.setName(v, i, 3, 1, 0x409)
    font['OS/2'].achVendID, font['head'].fontRevision = 'NONE', float(VERSION)   # not Vercel's build, so not their tag
    for i in (16, 17, 21, 22, 25): name.removeNames(nameID=i)
    if 'meta' in font: del font['meta']
    rest = 0x2                                            # "leave this out of the style's name"
    buildStatTable(font, [
        dict(tag='LINE', name='Line', values=[dict(value=0, name='Text', flags=rest), dict(value=100, name='Line')]),
        dict(tag='DOTS', name='Dot size', values=[dict(value=100, name='Normal', flags=rest)]),
        dict(tag='SQRE', name='Square', values=[dict(value=0, name='Round', flags=rest), dict(value=100, name='Square')]),
        dict(tag='opsz', name='Optical size', values=[dict(value=LARGE, name='Display', flags=rest), dict(value=TINY, name='Small')])],
        elidedFallbackName=2)
    gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 0x000A}; font['gasp'] = gasp
    font['head'].flags &= ~0x1C
    font.save(out + '.ttf'); font.flavor = 'woff2'; font.save(out + '.woff2')
    print(len(order), 'glyphs,', len(loads), 'can load,', len(forms), 'can form')


if __name__ == '__main__': build(*sys.argv[1:3])
