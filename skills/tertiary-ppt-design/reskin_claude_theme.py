#!/usr/bin/env python3
"""Reskin a Tertiary course deck onto the Claude house theme (reference: TGS-2025052468 v17).

Theme: Cambria titles / Calibri body, cream FAF9F5 + ink 21201C backgrounds, terracotta D97757,
teal 3A7D7B, white cards. Content and slide order are untouched; only colours, fonts, the compact
header chrome and the cover slide change.

usage: reskin_claude_theme.py SRC.pptx OUT.pptx --code C141 --kind NON-WSQ --title "Course Title"
                              --version "Version 2.0  ·  10 Oct 2026" [--dark-deck]
"""
import argparse, colorsys, copy, re
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR

A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
INK, CREAM, ACC, ACC_D, TEAL = '21201C', 'FAF9F5', 'D97757', 'C2603F', '3A7D7B'
PANEL, GREY, GREY_L, LINE, GREEN, AMBER, RED = '2E2C26', '6B6862', '8A867D', 'E8E5DE', '4A8F5F', 'C88A2E', 'B5483A'


def map_color(hx, role, bold=False, dark_deck=False):
    hx = hx.upper()
    r, g, b = (int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    hd = h * 360
    if hx == 'FFFFFF':
        if role == 'bg':
            return CREAM
        if role == 'line':
            return LINE
        return 'FFFFFF'
    if dark_deck:  # dark-on-light inversion for all-dark decks
        if role == 'bg' and l < 0.3:
            return CREAM
        if role == 'fill' and l < 0.07:
            return CREAM
        if role == 'fill' and l < 0.3:
            return 'FFFFFF'
        if role == 'line' and l < 0.35 and s < 0.5:
            return LINE
        if role == 'text' and l > 0.8 and s < 0.95:
            return INK
        if role == 'text' and 0.55 < l <= 0.8 and s < 0.5:
            return GREY
    # dark family
    if l < 0.27 and not (s > 0.75 and l > 0.2):
        if role == 'text':
            return INK
        if role == 'bg':
            return INK
        if role == 'line':
            return '3A3832'
        return INK if l < 0.14 else PANEL
    # light tints
    if l > 0.9:
        if role == 'text':
            return LINE
        if role == 'line':
            return LINE
        if role == 'bg':
            return CREAM
        if s > 0.25:
            if 0.33 <= h <= 0.55:
                return 'EAF2EF'
            if 0.06 <= h <= 0.17:
                return 'FBF1DF'
            if h < 0.05 or h > 0.92:
                return 'FBE9E4'
            if 0.7 <= h <= 0.85:
                return 'F3ECE8'
        return 'FFFFFF'
    # neutrals
    if s < 0.3:
        if l > 0.8:
            return LINE if role in ('line', 'fill', 'bg') else 'B9B4A9'
        if role == 'text':
            return GREY_L if l > 0.55 else GREY
        return GREY_L if l > 0.55 else GREY
    # chromatic mid colours
    if hd < 18 or hd >= 340:
        return RED
    if hd < 62:
        return AMBER
    if hd < 150:
        return GREEN
    if hd < 200:
        return TEAL
    if hd < 250:
        # light-blue code text on dark panels
        if role == 'text' and l > 0.7:
            return 'F0B89E'
        return ACC if (role != 'text' or bold) else ACC_D
    return ACC_D


def role_of(el):
    for anc in el.iterancestors():
        t = etree.QName(anc).localname
        if t in ('rPr', 'defRPr', 'endParaRPr'):
            return 'text', anc.get('b') == '1'
        if t in ('ln', 'lnL', 'lnR', 'lnT', 'lnB'):
            return 'line', False
        if t in ('bg', 'bgPr'):
            return 'bg', False
        if t in ('effectLst', 'outerShdw', 'innerShdw', 'prstShdw'):
            return None, False
    return 'fill', False


def recolor_part(root, dark_deck):
    for el in root.iter('{%s}srgbClr' % A):
        role, bold = role_of(el)
        if role is None:
            continue
        el.set('val', map_color(el.get('val'), role, bold, dark_deck))


MONO = ('Courier', 'Consolas', 'Menlo', 'Mono')


def refont_part(root):
    for rpr in list(root.iter('{%s}rPr' % A)) + list(root.iter('{%s}defRPr' % A)) + list(root.iter('{%s}endParaRPr' % A)):
        sz = int(rpr.get('sz') or 0)
        bold = rpr.get('b') == '1'
        for tag in ('latin', 'ea', 'cs'):
            for f in rpr.findall('{%s}%s' % (A, tag)):
                face = f.get('typeface') or ''
                if any(m in face for m in MONO):
                    f.set('typeface', 'Courier New' if 'Aptos' in face else face)
                    continue
                serif = sz >= 2600 or (bold and 1350 <= sz <= 2200)
                f.set('typeface', 'Cambria' if serif else 'Calibri')
    # kickers: small bold ALL-CAPS labels -> terracotta like the reference
    for r in root.iter('{%s}r' % A):
        rpr = r.find('{%s}rPr' % A); t = r.find('{%s}t' % A)
        if rpr is None or t is None or not t.text:
            continue
        sz = int(rpr.get('sz') or 0)
        clr = rpr.find('.//{%s}srgbClr' % A)
        if rpr.get('b') == '1' and 1000 <= sz <= 1400 and t.text.upper() == t.text and len(t.text) > 6 \
                and clr is not None and clr.get('val') == TEAL:
            clr.set('val', ACC)
    # theme-less runs: chart txPr etc. handled above; theme fonts patched separately


def patch_theme(part_xml):
    x = part_xml
    x = re.sub(r'(<a:majorFont>\s*<a:latin typeface=")[^"]*', r'\1Cambria', x)
    x = re.sub(r'(<a:minorFont>\s*<a:latin typeface=")[^"]*', r'\1Calibri', x)
    return x


def strip_compact_chrome(slide):
    """Remove the compact-v2 header left bar + rule (the reference has neither)."""
    for sh in list(slide.shapes):
        try:
            l, t, w, h = (Emu(v).inches for v in (sh.left, sh.top, sh.width, sh.height))
        except Exception:
            continue
        if sh.shape_type == 1 and abs(l) < 0.02 and abs(t) < 0.02 and 0.15 <= w <= 0.25 and 1.3 <= h <= 1.7:
            sh._element.getparent().remove(sh._element)
        elif sh.shape_type == 1 and h <= 0.03 and 1.5 <= t <= 1.65 and w > 10:
            sh._element.getparent().remove(sh._element)


def strip_footer_band(slide):
    """Dark full-width footer band (some decks) -> plain footer like the reference."""
    band = False
    for sh in list(slide.shapes):
        try:
            l, t, w, h = (Emu(v).inches for v in (sh.left, sh.top, sh.width, sh.height))
        except Exception:
            continue
        if sh.shape_type == 1 and t >= 6.8 and h <= 0.6 and w >= 12.5 and not sh.has_text_frame or \
                (sh.shape_type == 1 and t >= 6.8 and h <= 0.6 and w >= 12.5 and not sh.text_frame.text.strip()):
            sh._element.getparent().remove(sh._element)
            band = True
    if band:
        for sh in slide.shapes:
            if sh.has_text_frame and Emu(sh.top).inches >= 6.8:
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        try:
                            if str(r.font.color.rgb) == 'FFFFFF':
                                r.font.color.rgb = RGBColor.from_string(GREY)
                        except Exception:
                            pass


def _fill_hex(sh):
    try:
        if sh.fill.type == 1:
            return str(sh.fill.fore_color.rgb)
    except Exception:
        pass
    return None


def fix_white_on_white(slide):
    """White text sitting on a white/cream card (code panels in inverted dark decks) -> ink card."""
    shapes = [sh for sh in slide.shapes if sh.shape_type in (1, 17)]
    for sh in shapes:
        if not sh.has_text_frame or not sh.text_frame.text.strip():
            continue
        white = False
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                try:
                    if str(r.font.color.rgb) in ('FFFFFF', 'FAF9F5') and r.text.strip():
                        white = True
                except Exception:
                    pass
        if not white:
            continue
        x0, y0, x1, y1 = sh.left, sh.top, sh.left + sh.width, sh.top + sh.height
        best = None
        for c in shapes:
            if c is sh or c.shape_type != 1:
                continue
            f = _fill_hex(c)
            if f not in ('FFFFFF', CREAM):
                continue
            if c.left <= x0 + 20000 and c.top <= y0 + 20000 and c.left + c.width >= x1 - 20000 and c.top + c.height >= y1 - 20000:
                area = c.width * c.height
                if best is None or area < best[0]:
                    best = (area, c)
        own = _fill_hex(sh)
        target = sh if own in ('FFFFFF', CREAM) else (best[1] if best else None)
        if target is not None and target.width * target.height < Emu(Inches(13)) * Emu(Inches(7)):
            target.fill.solid()
            target.fill.fore_color.rgb = RGBColor.from_string(INK)


def solid(shape, hexv):
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor.from_string(hexv)
    shape.line.fill.background()


def tbox(slide, x, y, w, h, text, size, color, bold=False, font='Calibri', anchor=None):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.background()
    sh.line.fill.background()
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor or MSO_ANCHOR.TOP
    for i, line in enumerate(text.split('\n')):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = 1
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = font
        r.font.color.rgb = RGBColor.from_string(color)
    return sh


def harvest_cover(prs):
    """Small logos + duration/TSC lines from the original cover (before it is rebuilt)."""
    s = prs.slides[0]
    logos, lines = [], []
    for sh in s.shapes:
        if sh.shape_type == 13:
            w, h = Emu(sh.width).inches, Emu(sh.height).inches
            if w <= 3.0 and h <= 3.0 and w * h < 5:
                logos.append((sh.image.blob, sh.image.ext, w / h, Emu(sh.left).inches, Emu(sh.top).inches))
        elif sh.has_text_frame:
            for para in sh.text_frame.paragraphs:
                t = ''.join(r.text for r in para.runs).strip()
                if re.search(r'\b(days?|hours?|TSC|ICT-|SSG)\b', t, re.I) and len(t) < 160:
                    lines.append(t)
    logos.sort(key=lambda x: (x[4], x[3]))
    return logos, lines


def rebuild_cover(prs, a, logos=(), lines=()):
    s = prs.slides[0]
    for sh in list(s.shapes):
        sh._element.getparent().remove(sh._element)
    bg = s.background.fill
    bg.solid()
    bg.fore_color.rgb = RGBColor.from_string(INK)
    c1 = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(10.4), Inches(-1.6), Inches(4.6), Inches(4.6))
    solid(c1, ACC)
    c2 = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(11.6), Inches(4.4), Inches(3.4), Inches(3.4))
    solid(c2, TEAL)
    # soften the circles like the reference (muted tint over the dark ground)
    for sh, alpha in ((c1, 28000), (c2, 22000)):
        clr = sh.fill._xPr.find('.//{%s}srgbClr' % A)
        al = etree.SubElement(clr, '{%s}alpha' % A)
        al.set('val', str(alpha))
    label = f'WSQ COURSE CODE  •  {a.code}' if a.kind == 'WSQ' else f'{a.kind} COURSE  •  {a.code}'
    tbox(s, 0.9, 1.5, 10, 0.4, label, 14, ACC, True)
    if logos:
        import io
        x, hgt = 0.9, 0.7
        total = sum(hgt * r for _, _, r, _, _ in logos) + 0.2 * (len(logos) + 1) + 0.15 * (len(logos) - 1)
        pill = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(0.4), Inches(total), Inches(0.95))
        solid(pill, CREAM)
        pill.adjustments[0] = 0.18
        cx = 0.9 + 0.2
        for blob, ext, ratio, _, _ in logos:
            s.shapes.add_picture(io.BytesIO(blob), Inches(cx), Inches(0.525), height=Inches(hgt))
            cx += hgt * ratio + 0.15
    if lines and a.kind == 'WSQ':
        tbox(s, 0.9, 4.95, 10.5, 0.8, '\n'.join(dict.fromkeys(lines)), 13, 'B9B4A9')
    n = len(a.title)
    tbox(s, 0.85, 2.0, 11.2, 2.9, a.title, 52 if n <= 52 else (44 if n <= 70 else 38), 'FFFFFF', True, 'Cambria')
    tbox(s, 0.9, 5.7, 11, 0.7, 'Tertiary Infotech Academy Pte Ltd\nUEN: 201200696W', 15, 'FFFFFF', True)
    tbox(s, 0.9, 6.75, 11.5, 0.35,
         'www.tertiarycourses.com.sg   |   enquiry@tertiaryinfotech.com   |   +65 6100 0613', 12, 'B9B4A9')
    tbox(s, 8.6, 1.5, 4.13, 0.4, a.version, 13, 'B9B4A9').text_frame.paragraphs[0].alignment = 3
    tbox(s, 7.83, 6.95, 5.0, 0.3, '© Tertiary Infotech Academy Pte Ltd', 9, GREY_L).text_frame.paragraphs[0].alignment = 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--code', required=True); ap.add_argument('--kind', required=True)
    ap.add_argument('--title', required=True); ap.add_argument('--version', required=True)
    ap.add_argument('--dark-deck', action='store_true')
    ap.add_argument('--keep-cover', action='store_true')
    ap.add_argument('--replace', action='append', default=[], help='OLD=NEW text fix on non-cover slides')
    a = ap.parse_args()

    prs = Presentation(a.src)
    for s in prs.slides:
        strip_compact_chrome(s)
        strip_footer_band(s)
    if not a.keep_cover:
        logos, lines = harvest_cover(prs) if a.kind == 'WSQ' else ([], [])
        for pair in a.replace:
            o, n = pair.split('=', 1)
            lines = [l.replace(o, n) for l in lines]
        rebuild_cover(prs, a, logos, lines)
    for pair in a.replace:
        old, new = pair.split('=', 1)
        for sl in list(prs.slides)[1:]:
            for sh in sl.shapes:
                if not sh.has_text_frame:
                    continue
                for para in sh.text_frame.paragraphs:
                    t = ''.join(r.text for r in para.runs)
                    if old in t and para.runs:
                        para.runs[0].text = t.replace(old, new)
                        for r in para.runs[1:]:
                            r.text = ''
    # recolour/refont every XML part (slides, layouts, masters, charts)
    parts = set()
    for s in prs.slides:
        parts.add(s.part)
        for rel in s.part.rels.values():
            if 'chart' in rel.reltype and not rel.is_external:
                parts.add(rel.target_part)
    for lay in prs.slide_layouts:
        parts.add(lay.part)
    for m in prs.slide_masters:
        parts.add(m.part)
        for rel in m.part.rels.values():
            if rel.reltype.endswith('/theme'):
                th = rel.target_part
                th._blob = patch_theme(th.blob.decode('utf8')).encode('utf8')
    cover = prs.slides[0].part if not a.keep_cover else None
    for p in parts:
        root = p._element
        if p is cover:
            continue
        recolor_part(root, a.dark_deck)
        refont_part(root)
        # slides with no explicit bg inherit the (recoloured) master/layout bg; add cream where white default
    for s in list(prs.slides)[(0 if a.keep_cover else 1):]:
        fix_white_on_white(s)
        cSld = s._element.find('{http://schemas.openxmlformats.org/presentationml/2006/main}cSld')
        if cSld.find('{http://schemas.openxmlformats.org/presentationml/2006/main}bg') is None:
            s.background.fill.solid()
            s.background.fill.fore_color.rgb = RGBColor.from_string(CREAM)
    prs.save(a.out)
    print('saved', a.out)


if __name__ == '__main__':
    main()
