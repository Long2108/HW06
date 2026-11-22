from pathlib import Path
import re, html
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Preformatted

root=Path.cwd()
pdfmetrics.registerFont(TTFont('Arial',r'C:\Windows\Fonts\arial.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Bold',r'C:\Windows\Fonts\arialbd.ttf'))
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyVI',parent=styles['BodyText'],fontName='Arial',fontSize=9.4,leading=13.2,spaceAfter=5,wordWrap='CJK'))
styles.add(ParagraphStyle(name='H1VI',parent=styles['Heading1'],fontName='Arial-Bold',fontSize=17,leading=21,spaceBefore=9,spaceAfter=8,textColor=colors.HexColor('#174a7e')))
styles.add(ParagraphStyle(name='H2VI',parent=styles['Heading2'],fontName='Arial-Bold',fontSize=13,leading=16,spaceBefore=8,spaceAfter=5,textColor=colors.HexColor('#226699')))
styles.add(ParagraphStyle(name='H3VI',parent=styles['Heading3'],fontName='Arial-Bold',fontSize=11,leading=14,spaceBefore=6,spaceAfter=3))
styles.add(ParagraphStyle(name='CodeVI',parent=styles['Code'],fontName='Arial',fontSize=7.5,leading=10,backColor=colors.HexColor('#f1f3f5'),borderPadding=5))

def inline(s):
    s=html.escape(s.strip())
    s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
    s=re.sub(r'`(.+?)`',r'<font name="Arial">\1</font>',s)
    s=re.sub(r'\[(.+?)\]\((.+?)\)',r'\1 (\2)',s)
    return s

def build(src,dst):
    lines=src.read_text(encoding='utf-8-sig').splitlines(); story=[]; code=[]; in_code=False
    for ln in lines:
        if ln.startswith('```'):
            if in_code:
                story.append(Preformatted('\n'.join(code),styles['CodeVI'])); story.append(Spacer(1,4)); code=[]
            in_code=not in_code; continue
        if in_code: code.append(ln); continue
        if not ln.strip() or ln.strip()=='---': story.append(Spacer(1,3)); continue
        if ln.startswith('# '): story.append(Paragraph(inline(ln[2:]),styles['H1VI']))
        elif ln.startswith('## '): story.append(Paragraph(inline(ln[3:]),styles['H2VI']))
        elif ln.startswith('### '): story.append(Paragraph(inline(ln[4:]),styles['H3VI']))
        elif ln.startswith('|'):
            cells=[c.strip() for c in ln.strip('|').split('|')]
            if all(not c or set(c)<=set('-: ') for c in cells): continue
            story.append(Paragraph(' · '.join(inline(c) for c in cells if c),styles['BodyVI']))
        elif ln.startswith('> '): story.append(Paragraph('<i>'+inline(ln[2:])+'</i>',styles['BodyVI']))
        elif re.match(r'^\s*[-*] ',ln): story.append(Paragraph('• '+inline(re.sub(r'^\s*[-*] ','',ln)),styles['BodyVI']))
        elif re.match(r'^\s*\d+\. ',ln): story.append(Paragraph(inline(ln),styles['BodyVI']))
        else: story.append(Paragraph(inline(ln),styles['BodyVI']))
    def footer(c,d):
        c.saveState(); c.setFont('Arial',8); c.setFillColor(colors.grey); c.drawString(18*mm,12*mm,'HW05 · Vũ Hoàng Long · 23120058'); c.drawRightString(192*mm,12*mm,str(d.page)); c.restoreState()
    doc=SimpleDocTemplate(str(dst),pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=16*mm,bottomMargin=20*mm,title=src.stem,author='Vũ Hoàng Long')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)

for s,d in [('docs/HW05-REPORT.md','docs/pdf/23120058_HW05_Report.pdf'),('docs/AI-CRITIQUE.md','docs/pdf/23120058_AI_Critique.pdf'),('docs/AI-AUDIT.md','docs/pdf/23120058_AI_Audit.pdf')]: build(root/s,root/d)

