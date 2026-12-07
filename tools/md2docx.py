import io, os, re, zipfile

def esc(t):
    t = t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return t

def runs(text, base_rpr=''):
    out = []
    parts = re.split(r'(\*\*[^*]+\*\*|`[^`]+`)', text)
    for p in parts:
        if not p: continue
        if p.startswith('**') and p.endswith('**'):
            out.append('<w:r><w:rPr>' + base_rpr + '<w:b/><w:bCs/></w:rPr><w:t xml:space="preserve">' + esc(p[2:-2]) + '</w:t></w:r>')
        elif p.startswith('`') and p.endswith('`'):
            out.append('<w:r><w:rPr>' + base_rpr + '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:color w:val="B45309"/></w:rPr><w:t xml:space="preserve">' + esc(p[1:-1]) + '</w:t></w:r>')
        else:
            out.append('<w:r><w:rPr>' + base_rpr + '</w:rPr><w:t xml:space="preserve">' + esc(p) + '</w:t></w:r>')
    return ''.join(out)

def para(text, style=None, spacing='120'):
    st = '<w:pPr>' + (('<w:pStyle w:val="%s"/>' % style) if style else '') + '<w:spacing w:after="' + spacing + '"/></w:pPr>'
    return '<w:p>' + st + runs(text) + '</w:p>'

def table(rows):
    xml = ['<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="9360" w:type="dxa"/><w:tblBorders>' +
           ''.join(['<w:%s w:val="single" w:sz="4" w:space="0" w:color="C9CEDB"/>' % b for b in ['top','left','bottom','right','insideH','insideV']]) +
           '</w:tblBorders></w:tblPr>']
    for i, r in enumerate(rows):
        xml.append('<w:tr>')
        for c in r:
            shd = '<w:shd w:val="clear" w:color="auto" w:fill="EEF0F8"/>' if i == 0 else ''
            xml.append('<w:tc><w:tcPr><w:tcW w:w="2400" w:type="dxa"/>' + shd + '<w:vAlign w:val="center"/></w:tcPr>' +
                       '<w:p><w:pPr><w:spacing w:after="40"/></w:pPr>' + runs(c, '<w:b/>' if i == 0 else '') + '</w:p></w:tc>')
        xml.append('</w:tr>')
    xml.append('</w:tbl>')
    xml.append(para('', spacing='80'))
    return ''.join(xml)

src = io.open(r'D:\\Documents\\Axure_2\\需求规格说明书.md', encoding='utf-8').read()
lines = src.split(chr(10))
body = []
i = 0
while i < len(lines):
    l = lines[i]
    if l.startswith('```'):
        i += 1; buf = []
        while i < len(lines) and not lines[i].startswith('```'):
            buf.append(lines[i]); i += 1
        i += 1
        for b in buf:
            body.append('<w:p><w:pPr><w:pStyle w:val="Code"/></w:pPr>' + runs(b) + '</w:p>')
        body.append(para('', spacing='80'))
        continue
    if l.startswith('|') and i + 1 < len(lines) and set(lines[i+1].replace('|','').replace(' ','')) <= set('-:'):
        rows = [[c.strip() for c in l.strip().strip('|').split('|')]]
        i += 2
        while i < len(lines) and lines[i].startswith('|'):
            rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')]); i += 1
        body.append(table(rows))
        continue
    if l.startswith('# '):
        body.append(para(l[2:], 'Heading1', '200'))
    elif l.startswith('## '):
        body.append(para(l[3:], 'Heading2', '160'))
    elif l.startswith('### '):
        body.append(para(l[4:], 'Heading3', '140'))
    elif l.startswith('- '):
        body.append('<w:p><w:pPr><w:ind w:left="360"/><w:spacing w:after="60"/></w:pPr>' + runs('• ' + l[2:]) + '</w:p>')
    elif re.match(r'^\d+\. ', l):
        body.append('<w:p><w:pPr><w:ind w:left="360"/><w:spacing w:after="60"/></w:pPr>' + runs(l) + '</w:p>')
    elif l.startswith('> '):
        body.append('<w:p><w:pPr><w:ind w:left="360"/><w:spacing w:after="80"/><w:pBdr><w:left w:val="single" w:sz="18" w:space="6" w:color="8B5CF6"/></w:pBdr></w:pPr>' + runs(l[2:], '<w:i/><w:color w:val="4B5563"/>') + '</w:p>')
    elif l.strip() == '':
        pass
    else:
        body.append(para(l))
    i += 1

doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
       '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>' +
       ''.join(body) +
       '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134"/></w:sectPr>' +
       '</w:body></w:document>')

def style(sid, name, sz, bold, color, before, after, outline=None):
    return ('<w:style w:type="paragraph" w:styleId="%s"><w:name w:val="%s"/><w:basedOn w:val="Normal"/>' +
            '<w:pPr><w:spacing w:before="%d" w:after="%d"/>%s</w:pPr>' +
            '<w:rPr><w:rFonts w:ascii="Microsoft YaHei" w:hAnsi="Microsoft YaHei" w:eastAsia="Microsoft YaHei"/>%s<w:sz w:val="%d"/><w:szCs w:val="%d"/><w:color w:val="%s"/></w:rPr></w:style>') % (
            sid, name, before, after, ('<w:outlineLvl w:val="%d"/>' % outline) if outline is not None else '',
            '<w:b/>' if bold else '', sz, sz, color)

styles = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
          '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">' +
          '<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Microsoft YaHei" w:hAnsi="Microsoft YaHei" w:eastAsia="Microsoft YaHei"/><w:sz w:val="21"/></w:rPr></w:rPrDefault></w:docDefaults>' +
          '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:rPr><w:rFonts w:ascii="Microsoft YaHei" w:hAnsi="Microsoft YaHei" w:eastAsia="Microsoft YaHei"/><w:sz w:val="21"/></w:rPr></w:style>' +
          style('Heading1', 'heading 1', 36, True, '5B21B6', 320, 160, 0) +
          style('Heading2', 'heading 2', 28, True, '1F2937', 260, 120, 1) +
          style('Heading3', 'heading 3', 24, True, '374151', 200, 100, 2) +
          '<w:style w:type="paragraph" w:styleId="Code"><w:name w:val="Code"/><w:basedOn w:val="Normal"/><w:pPr><w:shd w:val="clear" w:color="auto" w:fill="F4F5FA"/><w:spacing w:after="0"/><w:ind w:left="200"/></w:pPr><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="19"/><w:color w:val="374151"/></w:rPr></w:style>' +
          '<w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/></w:style>' +
          '</w:styles>')

ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
      '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">' +
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>' +
      '<Default Extension="xml" ContentType="application/xml"/>' +
      '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>' +
      '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>' +
      '</Types>')
rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>' +
        '</Relationships>')
drels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
         '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
         '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>' +
         '</Relationships>')
out = r'D:\\Documents\\Axure_2\\需求规格说明书.docx'
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', ct)
    z.writestr('_rels/.rels', rels)
    z.writestr('word/_rels/document.xml.rels', drels)
    z.writestr('word/document.xml', doc)
    z.writestr('word/styles.xml', styles)
print('docx bytes:', os.path.getsize(out), 'paragraphs:', len(body))
