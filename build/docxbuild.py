# -*- coding: utf-8 -*-
"""SIer 納品体裁の docx を組み立てる共通ビルダー。

OOXML の子要素順序は厳格なため、pPr / tcPr / tblPr / sectPr へ要素を足すときは
必ず insert_ordered() を通す。順序を破ると Word はファイルを開けてもページ分割や
PDF 出力で異常終了する。
"""
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn, nsdecls
from docx.oxml import OxmlElement, parse_xml

# ---------------------------------------------------------------- 順序定義

PPR_ORDER = [
    'pStyle', 'keepNext', 'keepLines', 'pageBreakBefore', 'framePr', 'widowControl',
    'numPr', 'suppressLineNumbers', 'pBdr', 'shd', 'tabs', 'suppressAutoHyphens',
    'kinsoku', 'wordWrap', 'overflowPunct', 'topLinePunct', 'autoSpaceDE',
    'autoSpaceDN', 'bidi', 'adjustRightInd', 'snapToGrid', 'spacing', 'ind',
    'contextualSpacing', 'mirrorIndents', 'suppressOverlap', 'jc', 'textDirection',
    'textAlignment', 'textboxTightWrap', 'outlineLvl', 'divId', 'cnfStyle',
    'rPr', 'sectPr', 'pPrChange',
]
TCPR_ORDER = [
    'cnfStyle', 'tcW', 'gridSpan', 'hMerge', 'vMerge', 'tcBorders', 'shd',
    'noWrap', 'tcMar', 'textDirection', 'tcFitText', 'vAlign', 'hideMark',
]
TBLPR_ORDER = [
    'tblStyle', 'tblpPr', 'tblOverlap', 'bidiVisual', 'tblStyleRowBandSize',
    'tblStyleColBandSize', 'tblW', 'jc', 'tblCellSpacing', 'tblInd', 'tblBorders',
    'shd', 'tblLayout', 'tblCellMar', 'tblLook', 'tblCaption', 'tblDescription',
]
TRPR_ORDER = [
    'cnfStyle', 'divId', 'gridBefore', 'gridAfter', 'wBefore', 'wAfter',
    'cantSplit', 'trHeight', 'tblHeader', 'tblCellSpacing', 'jc', 'hidden',
]
SECTPR_ORDER = [
    'footnotePr', 'endnotePr', 'type', 'pgSz', 'pgMar', 'paperSrc', 'pgBorders',
    'lnNumType', 'pgNumType', 'cols', 'formProt', 'vAlign', 'noEndnote',
    'titlePg', 'textDirection', 'bidi', 'rtlGutter', 'docGrid', 'printerSettings',
]

_ORDERS = {
    'pPr': PPR_ORDER, 'tcPr': TCPR_ORDER, 'tblPr': TBLPR_ORDER,
    'trPr': TRPR_ORDER, 'sectPr': SECTPR_ORDER,
}


def insert_ordered(parent, child):
    """parent(pPr/tcPr/tblPr/trPr/sectPr) へ child を正しい位置に挿入する。"""
    order = _ORDERS[parent.tag.split('}')[-1]]
    tag = child.tag.split('}')[-1]
    if tag not in order:
        parent.append(child)
        return child
    idx = order.index(tag)
    for existing in parent:
        etag = existing.tag.split('}')[-1]
        if etag in order and order.index(etag) > idx:
            existing.addprevious(child)
            return child
    parent.append(child)
    return child


def el(tag, **attrs):
    e = OxmlElement('w:' + tag)
    for k, v in attrs.items():
        e.set(qn('w:' + k), str(v))
    return e


# ---------------------------------------------------------------- 配色/字体

C_MAIN = '1F3864'      # 濃紺（見出し・表ヘッダー）
C_SUB = '2E74B5'       # 青（見出し2）
C_ACCENT = '7F7F7F'    # 灰
C_HDRBG = 'DCE6F1'     # 表ヘッダー背景
C_CODEBG = 'F2F2F2'    # コード背景
C_NOTEBG = 'FFF7E6'    # 注記背景
C_WARNBG = 'FDECEA'    # 警告背景

F_MINCHO = '游明朝'
F_GOTHIC = '游ゴシック'
F_CODE = 'Consolas'
F_CODE_EA = 'ＭＳ ゴシック'


def set_run_font(run, ascii_font, ea_font, size=None, bold=None,
                 color=None, italic=None):
    run.font.name = ascii_font
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.insert(0, rfonts)
    rfonts.set(qn('w:ascii'), ascii_font)
    rfonts.set(qn('w:hAnsi'), ascii_font)
    rfonts.set(qn('w:eastAsia'), ea_font)
    rfonts.set(qn('w:cs'), ascii_font)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)


# ---------------------------------------------------------------- ドキュメント

class DocBuilder:
    def __init__(self, title, subtitle, doc_no, version, date, author,
                 classification='社外秘', base_font_size=10.5):
        self.title = title
        self.subtitle = subtitle
        self.doc_no = doc_no
        self.version = version
        self.date = date
        self.author = author
        self.classification = classification
        self.base = base_font_size
        self.doc = Document()
        self._setup_styles()
        self._setup_page(self.doc.sections[0], cover=True)
        self.heading_count = {1: 0, 2: 0, 3: 0}

    # -------------------------------------------------- スタイル
    def _setup_styles(self):
        st = self.doc.styles
        normal = st['Normal']
        normal.font.name = F_MINCHO
        normal.font.size = Pt(self.base)
        rpr = normal.element.get_or_add_rPr()
        rfonts = rpr.find(qn('w:rFonts'))
        if rfonts is None:
            rfonts = OxmlElement('w:rFonts')
            rpr.insert(0, rfonts)
        for k in ('ascii', 'hAnsi', 'cs'):
            rfonts.set(qn('w:' + k), 'Century')
        rfonts.set(qn('w:eastAsia'), F_MINCHO)
        normal.paragraph_format.space_after = Pt(4)
        normal.paragraph_format.line_spacing = 1.15

        specs = {
            'Heading 1': (16, True, C_MAIN, F_GOTHIC, 16, 6),
            'Heading 2': (13, True, C_SUB, F_GOTHIC, 12, 4),
            'Heading 3': (11.5, True, '333333', F_GOTHIC, 9, 3),
            'Heading 4': (10.5, True, '555555', F_GOTHIC, 7, 2),
        }
        for name, (sz, bold, col, ea, before, after) in specs.items():
            s = st[name]
            s.font.size = Pt(sz)
            s.font.bold = bold
            s.font.color.rgb = RGBColor.from_string(col)
            s.font.name = ea
            r = s.element.get_or_add_rPr()
            rf = r.find(qn('w:rFonts'))
            if rf is None:
                rf = OxmlElement('w:rFonts')
                r.insert(0, rf)
            for k in ('ascii', 'hAnsi', 'cs'):
                rf.set(qn('w:' + k), 'Segoe UI')
            rf.set(qn('w:eastAsia'), ea)
            s.paragraph_format.space_before = Pt(before)
            s.paragraph_format.space_after = Pt(after)
            s.paragraph_format.keep_with_next = True

    # -------------------------------------------------- ページ
    def _setup_page(self, section, cover=False):
        section.page_width = Mm(210)
        section.page_height = Mm(297)
        section.top_margin = Mm(22)
        section.bottom_margin = Mm(20)
        section.left_margin = Mm(20)
        section.right_margin = Mm(20)
        section.header_distance = Mm(12)
        section.footer_distance = Mm(12)

    CONTENT_DXA = 9639  # A4縦・左右20mm の本文幅(DXA)

    # -------------------------------------------------- 低レベル
    def _p(self, text='', style=None, size=None, bold=False, color=None,
           align=None, ea=F_MINCHO, ascii_font='Century', space_after=None,
           space_before=None, indent=None, keep_next=False):
        p = self.doc.add_paragraph(style=style)
        if text:
            # 改行は run 内の <w:br/> にする（生の \n は Word で無視される）
            parts = str(text).split('\n')
            r = p.add_run(parts[0])
            set_run_font(r, ascii_font, ea, size=size or self.base,
                         bold=bold, color=color)
            for extra in parts[1:]:
                r.add_break()
                r.add_text(extra)
        if align is not None:
            p.alignment = align
        pf = p.paragraph_format
        if space_after is not None:
            pf.space_after = Pt(space_after)
        if space_before is not None:
            pf.space_before = Pt(space_before)
        if indent is not None:
            pf.left_indent = Mm(indent)
        if keep_next:
            pf.keep_with_next = True
        return p

    # -------------------------------------------------- 表紙
    def cover(self, extra_rows=None):
        for _ in range(4):
            self._p('', space_after=0)
        self._p(self.classification, size=10.5, bold=True, color='C00000',
                align=WD_ALIGN_PARAGRAPH.RIGHT, ea=F_GOTHIC, space_after=2)
        self._p(f'文書番号: {self.doc_no}', size=10, color=C_ACCENT,
                align=WD_ALIGN_PARAGRAPH.RIGHT, ea=F_GOTHIC, space_after=40)
        for _ in range(3):
            self._p('', space_after=0)
        self._p(self.title, size=26, bold=True, color=C_MAIN,
                align=WD_ALIGN_PARAGRAPH.CENTER, ea=F_GOTHIC,
                ascii_font='Segoe UI', space_after=8)
        self._p(self.subtitle, size=13, color=C_SUB,
                align=WD_ALIGN_PARAGRAPH.CENTER, ea=F_GOTHIC,
                ascii_font='Segoe UI', space_after=60)
        for _ in range(6):
            self._p('', space_after=0)

        rows = [('版数', self.version), ('発行日', self.date), ('作成者', self.author)]
        if extra_rows:
            rows.extend(extra_rows)
        t = self.doc.add_table(rows=len(rows), cols=2)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        self._table_layout(t, [2600, 5200])
        for i, (k, v) in enumerate(rows):
            self._cell_text(t.cell(i, 0), k, bold=True, size=10, ea=F_GOTHIC,
                            bg='F2F2F2')
            self._cell_text(t.cell(i, 1), v, size=10)
        self._table_borders(t, color='BFBFBF')
        self.page_break()

    # -------------------------------------------------- セクション切替
    def start_body_section(self):
        """表紙・改訂履歴の後に本文セクションを開始し、ヘッダー/フッターを付ける。"""
        sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        self._setup_page(sec)
        sec.header.is_linked_to_previous = False
        sec.footer.is_linked_to_previous = False

        sectPr = sec._sectPr
        pg = el('pgNumType', start='1')
        insert_ordered(sectPr, pg)

        # ヘッダー（左:文書名 / 右:文書番号）
        # タブストップは Header スタイル側の定義と競合して当てにならないため、
        # 罫線なしの 2 セル表で左右に振り分ける。
        hp = sec.header.paragraphs[0]
        hp.text = ''
        ht = sec.header.add_table(rows=1, cols=2, width=Mm(170))
        self._table_layout(ht, [6000, 3639])
        self._header_cell(ht.cell(0, 0), self.title, WD_ALIGN_PARAGRAPH.LEFT)
        self._header_cell(ht.cell(0, 1), self.doc_no, WD_ALIGN_PARAGRAPH.RIGHT)
        self._header_table_border(ht)

        # フッター（中央:ページ番号）
        fp = sec.footer.paragraphs[0]
        fp.text = ''
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r3 = fp.add_run('- ')
        set_run_font(r3, 'Segoe UI', F_GOTHIC, size=9, color=C_ACCENT)
        self._page_field(fp)
        r4 = fp.add_run(' -')
        set_run_font(r4, 'Segoe UI', F_GOTHIC, size=9, color=C_ACCENT)

        # 直前セクション（表紙側）はヘッダー/フッター無し
        first = self.doc.sections[0]
        first.header.is_linked_to_previous = False
        first.footer.is_linked_to_previous = False
        return sec

    def _header_cell(self, cell, text, align):
        cell.text = ''
        p = cell.paragraphs[0]
        r = p.add_run(text)
        set_run_font(r, 'Segoe UI', F_GOTHIC, size=9, color=C_ACCENT)
        p.alignment = align
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        tcPr = cell._tc.get_or_add_tcPr()
        insert_ordered(tcPr, el('vAlign', val='bottom'))
        self._cell_margins(cell, 0, 0)

    def _header_table_border(self, t):
        """下辺だけ細線、他は無し。"""
        tblPr = t._tbl.tblPr
        old = tblPr.find(qn('w:tblBorders'))
        if old is not None:
            tblPr.remove(old)
        # OOXML の tblBorders は top,left,bottom,right,insideH,insideV の順
        ordered = OxmlElement('w:tblBorders')
        for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
            if edge == 'bottom':
                ordered.append(el(edge, val='single', sz='4', space='0',
                                  color='BFBFBF'))
            else:
                ordered.append(el(edge, val='nil'))
        insert_ordered(tblPr, ordered)

    def _tabstop_right(self, p):
        pPr = p._p.get_or_add_pPr()
        tabs = OxmlElement('w:tabs')
        tab = el('tab', val='right', pos=str(self.CONTENT_DXA))
        tabs.append(tab)
        insert_ordered(pPr, tabs)

    def _bottom_border(self, p):
        pPr = p._p.get_or_add_pPr()
        pbdr = OxmlElement('w:pBdr')
        b = el('bottom', val='single', sz='4', space='1', color='BFBFBF')
        pbdr.append(b)
        insert_ordered(pPr, pbdr)

    def _page_field(self, p):
        r = p.add_run()
        set_run_font(r, 'Segoe UI', F_GOTHIC, size=9, color=C_ACCENT)
        fc = OxmlElement('w:fldChar')
        fc.set(qn('w:fldCharType'), 'begin')
        r._element.append(fc)
        r2 = p.add_run()
        set_run_font(r2, 'Segoe UI', F_GOTHIC, size=9, color=C_ACCENT)
        it = OxmlElement('w:instrText')
        it.set(qn('xml:space'), 'preserve')
        it.text = ' PAGE '
        r2._element.append(it)
        r3 = p.add_run()
        set_run_font(r3, 'Segoe UI', F_GOTHIC, size=9, color=C_ACCENT)
        fc2 = OxmlElement('w:fldChar')
        fc2.set(qn('w:fldCharType'), 'end')
        r3._element.append(fc2)

    # -------------------------------------------------- 目次
    def toc(self, heading='目 次', levels='1-3'):
        p = self._p(heading, size=18, bold=True, color=C_MAIN,
                    align=WD_ALIGN_PARAGRAPH.CENTER, ea=F_GOTHIC,
                    ascii_font='Segoe UI', space_after=14)
        self._no_outline(p)
        p2 = self.doc.add_paragraph()
        r = p2.add_run()
        fc = OxmlElement('w:fldChar')
        fc.set(qn('w:fldCharType'), 'begin')
        fc.set(qn('w:dirty'), 'true')
        r._element.append(fc)
        r2 = p2.add_run()
        it = OxmlElement('w:instrText')
        it.set(qn('xml:space'), 'preserve')
        it.text = f' TOC \\o "{levels}" \\h \\z \\u '
        r2._element.append(it)
        r3 = p2.add_run()
        fs = OxmlElement('w:fldChar')
        fs.set(qn('w:fldCharType'), 'separate')
        r3._element.append(fs)
        r4 = p2.add_run('［目次を更新してください: Ctrl+A → F9］')
        set_run_font(r4, 'Century', F_MINCHO, size=9, color=C_ACCENT)
        r5 = p2.add_run()
        fe = OxmlElement('w:fldChar')
        fe.set(qn('w:fldCharType'), 'end')
        r5._element.append(fe)
        self._enable_update_fields()
        self.page_break()

    def _no_outline(self, p):
        pPr = p._p.get_or_add_pPr()
        insert_ordered(pPr, el('outlineLvl', val='9'))

    def _enable_update_fields(self):
        settings = self.doc.settings.element
        for tag in ('updateFields',):
            if settings.find(qn('w:' + tag)) is not None:
                return
        uf = el('updateFields', val='true')
        # savePreviewPicture と compat の間が定位置。見つからなければ末尾。
        anchor = settings.find(qn('w:compat'))
        if anchor is not None:
            anchor.addprevious(uf)
        else:
            settings.append(uf)

    # -------------------------------------------------- 見出し
    def h1(self, text, numbered=True):
        self.heading_count[1] += 1
        self.heading_count[2] = 0
        self.heading_count[3] = 0
        label = f'第{self.heading_count[1]}章　{text}' if numbered else text
        p = self.doc.add_paragraph(style='Heading 1')
        r = p.add_run(label)
        set_run_font(r, 'Segoe UI', F_GOTHIC, size=16, bold=True, color=C_MAIN)
        pPr = p._p.get_or_add_pPr()
        pbdr = OxmlElement('w:pBdr')
        pbdr.append(el('bottom', val='single', sz='12', space='4', color=C_MAIN))
        insert_ordered(pPr, pbdr)
        insert_ordered(pPr, el('pageBreakBefore', val='1'))
        return p

    def h2(self, text):
        self.heading_count[2] += 1
        self.heading_count[3] = 0
        n = f'{self.heading_count[1]}.{self.heading_count[2]}'
        p = self.doc.add_paragraph(style='Heading 2')
        r = p.add_run(f'{n}　{text}')
        set_run_font(r, 'Segoe UI', F_GOTHIC, size=13, bold=True, color=C_SUB)
        return p

    def h3(self, text):
        self.heading_count[3] += 1
        n = f'{self.heading_count[1]}.{self.heading_count[2]}.{self.heading_count[3]}'
        p = self.doc.add_paragraph(style='Heading 3')
        r = p.add_run(f'{n}　{text}')
        set_run_font(r, 'Segoe UI', F_GOTHIC, size=11.5, bold=True, color='333333')
        return p

    def plain_heading(self, text, size=18):
        p = self._p(text, size=size, bold=True, color=C_MAIN,
                    align=WD_ALIGN_PARAGRAPH.CENTER, ea=F_GOTHIC,
                    ascii_font='Segoe UI', space_after=12)
        self._no_outline(p)
        return p

    # -------------------------------------------------- 本文
    def para(self, text, indent=0, size=None):
        return self._p(text, indent=indent, size=size)

    def bullets(self, items, level=0):
        for it in items:
            p = self.doc.add_paragraph(style='List Bullet')
            r = p.add_run(it)
            set_run_font(r, 'Century', F_MINCHO, size=self.base)
            p.paragraph_format.left_indent = Mm(6 + level * 6)
            p.paragraph_format.space_after = Pt(2)

    def numbers(self, items):
        for i, it in enumerate(items, 1):
            p = self.doc.add_paragraph()
            r = p.add_run(f'{i}. {it}')
            set_run_font(r, 'Century', F_MINCHO, size=self.base)
            p.paragraph_format.left_indent = Mm(8)
            p.paragraph_format.first_line_indent = Mm(-5)
            p.paragraph_format.space_after = Pt(2)

    def code(self, text, caption=None):
        if caption:
            self._p(caption, size=9, bold=True, color=C_ACCENT, ea=F_GOTHIC,
                    space_after=1, keep_next=True)
        lines = text.rstrip('\n').split('\n')
        t = self.doc.add_table(rows=1, cols=1)
        self._table_layout(t, [self.CONTENT_DXA])
        cell = t.cell(0, 0)
        cell.text = ''
        for i, ln in enumerate(lines):
            p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
            r = p.add_run(ln if ln else ' ')
            set_run_font(r, F_CODE, F_CODE_EA, size=8.5)
            pf = p.paragraph_format
            pf.space_after = Pt(0)
            pf.space_before = Pt(0)
            pf.line_spacing = 1.0
        self._cell_bg(cell, C_CODEBG)
        self._table_borders(t, color='D0D0D0', sz=4)
        self._cell_margins(cell, 80, 60)
        self._p('', size=4, space_after=2)
        return t

    def note(self, text, kind='note', title=None):
        bg = C_NOTEBG if kind == 'note' else C_WARNBG
        bar = 'ED7D31' if kind == 'note' else 'C00000'
        head = title or ('注記' if kind == 'note' else '注意')
        t = self.doc.add_table(rows=1, cols=1)
        self._table_layout(t, [self.CONTENT_DXA])
        cell = t.cell(0, 0)
        cell.text = ''
        p = cell.paragraphs[0]
        r = p.add_run(head + '　')
        set_run_font(r, 'Segoe UI', F_GOTHIC, size=9.5, bold=True, color=bar)
        r2 = p.add_run(text)
        set_run_font(r2, 'Century', F_MINCHO, size=9.5)
        p.paragraph_format.space_after = Pt(0)
        self._cell_bg(cell, bg)
        self._cell_margins(cell, 100, 70)
        tcPr = cell._tc.get_or_add_tcPr()
        borders = OxmlElement('w:tcBorders')
        borders.append(el('top', val='nil'))
        borders.append(el('left', val='single', sz='24', space='0', color=bar))
        borders.append(el('bottom', val='nil'))
        borders.append(el('right', val='nil'))
        insert_ordered(tcPr, borders)
        self._p('', size=4, space_after=2)
        return t

    # -------------------------------------------------- 表
    def table(self, headers, rows, widths=None, caption=None, font_size=9,
              header_bg=C_HDRBG, align_center_cols=None):
        if caption:
            self._p(caption, size=9.5, bold=True, color=C_MAIN, ea=F_GOTHIC,
                    space_after=2, keep_next=True)
        ncol = len(headers)
        if widths is None:
            widths = [self.CONTENT_DXA // ncol] * ncol
        else:
            total = sum(widths)
            widths = [int(w * self.CONTENT_DXA / total) for w in widths]
            widths[-1] = self.CONTENT_DXA - sum(widths[:-1])
        t = self.doc.add_table(rows=1 + len(rows), cols=ncol)
        self._table_layout(t, widths)
        for j, h in enumerate(headers):
            c = t.cell(0, j)
            self._cell_text(c, h, bold=True, size=font_size, ea=F_GOTHIC,
                            bg=header_bg, align=WD_ALIGN_PARAGRAPH.CENTER,
                            color=C_MAIN)
        trPr = t.rows[0]._tr.get_or_add_trPr()
        insert_ordered(trPr, el('tblHeader', val='true'))
        for i, row in enumerate(rows, 1):
            for j in range(ncol):
                val = row[j] if j < len(row) else ''
                al = (WD_ALIGN_PARAGRAPH.CENTER
                      if align_center_cols and j in align_center_cols else None)
                self._cell_text(t.cell(i, j), str(val), size=font_size, align=al)
        self._table_borders(t)
        self._p('', size=4, space_after=4)
        return t

    def _table_layout(self, t, widths):
        t.autofit = False
        tblPr = t._tbl.tblPr
        # 同一要素の重複は OOXML スキーマ違反になるので必ず既存を除いてから入れる
        for tag in ('tblW', 'tblLayout'):
            for old in tblPr.findall(qn('w:' + tag)):
                tblPr.remove(old)
        insert_ordered(tblPr, el('tblW', w=str(sum(widths)), type='dxa'))
        insert_ordered(tblPr, el('tblLayout', type='fixed'))
        grid = t._tbl.find(qn('w:tblGrid'))
        if grid is not None:
            t._tbl.remove(grid)
        grid = OxmlElement('w:tblGrid')
        for w in widths:
            grid.append(el('gridCol', w=str(w)))
        tblPr.addnext(grid)
        for row in t.rows:
            for idx, cell in enumerate(row.cells):
                tcPr = cell._tc.get_or_add_tcPr()
                old = tcPr.find(qn('w:tcW'))
                if old is not None:
                    tcPr.remove(old)
                insert_ordered(tcPr, el('tcW', w=str(widths[idx]), type='dxa'))

    def _table_borders(self, t, color='9BB0C9', sz=4):
        tblPr = t._tbl.tblPr
        old = tblPr.find(qn('w:tblBorders'))
        if old is not None:
            tblPr.remove(old)
        b = OxmlElement('w:tblBorders')
        for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
            b.append(el(edge, val='single', sz=str(sz), space='0', color=color))
        insert_ordered(tblPr, b)

    def _cell_bg(self, cell, color):
        tcPr = cell._tc.get_or_add_tcPr()
        old = tcPr.find(qn('w:shd'))
        if old is not None:
            tcPr.remove(old)
        insert_ordered(tcPr, el('shd', val='clear', color='auto', fill=color))

    def _cell_margins(self, cell, lr=80, tb=50):
        tcPr = cell._tc.get_or_add_tcPr()
        old = tcPr.find(qn('w:tcMar'))
        if old is not None:
            tcPr.remove(old)
        m = OxmlElement('w:tcMar')
        for tag, v in (('top', tb), ('left', lr), ('bottom', tb), ('right', lr)):
            m.append(el(tag, w=str(v), type='dxa'))
        insert_ordered(tcPr, m)

    def _cell_text(self, cell, text, bold=False, size=9, ea=F_MINCHO,
                   bg=None, align=None, color=None, ascii_font='Century'):
        cell.text = ''
        parts = str(text).split('\n')
        for i, part in enumerate(parts):
            p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
            r = p.add_run(part)
            set_run_font(r, ascii_font, ea, size=size, bold=bold, color=color)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            if align is not None:
                p.alignment = align
        if bg:
            self._cell_bg(cell, bg)
        self._cell_margins(cell, 70, 40)
        tcPr = cell._tc.get_or_add_tcPr()
        old = tcPr.find(qn('w:vAlign'))
        if old is None:
            insert_ordered(tcPr, el('vAlign', val='center'))

    # -------------------------------------------------- その他
    def page_break(self):
        p = self.doc.add_paragraph()
        p.add_run().add_break(WD_BREAK.PAGE)
        return p

    def revision_table(self, rows):
        self.plain_heading('改訂履歴')
        self.table(['版数', '改訂日', '改訂者', '改訂内容'], rows,
                   widths=[900, 1500, 1900, 5339], font_size=9.5,
                   align_center_cols=[0, 1])
        self.page_break()

    def save(self, path):
        self.doc.save(path)
        return path
