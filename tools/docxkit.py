import io, os, re, zipfile, json

def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

class Docx:
    def __init__(self):
        self.body = []
        self.media = []   # (name, bytes)
        self.rels = []    # (rid, target)
        self.rid = 10
        self.did = 100
    def add_image(self, path, width_in=2.5, caption=None):
        if not os.path.exists(path):
            self.body.append('<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:t>[缺图: %s]</w:t></w:r></w:p>' % esc(os.path.basename(path)))
            return
        from PIL import Image
        w, h = Image.open(path).size
        cx = int(width_in * 914400)
        cy = int(cx * h / w)
        name = 'image%d%s' % (len(self.media) + 1, os.path.splitext(path)[1].lower())
        self.media.append((name, open(path, 'rb').read()))
        self.rid += 1
        rid = 'rId%d' % self.rid
        self.rels.append((rid, 'media/' + name))
        self.did += 1
        did = self.did
        xml = ('<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:before="160" w:after="60"/></w:pPr><w:r><w:drawing>'
               '<wp:inline distT="0" distB="0" distL="0" distR="0">'
               '<wp:extent cx="%d" cy="%d"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
               '<wp:docPr id="%d" name="Picture %d"/>'
               '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
               '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
               '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
               '<pic:nvPicPr><pic:cNvPr id="%d" name="%s"/><pic:cNvPicPr/></pic:nvPicPr>'
               '<pic:blipFill><a:blip r:embed="%s"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
               '<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
               '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
               '</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>') % (cx, cy, did, did, did, esc(name), rid, cx, cy)
        self.body.append(xml)
        if caption:
            self.body.append('<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="200"/></w:pPr><w:r><w:rPr><w:sz w:val="17"/><w:color w:val="6B7280"/></w:rPr><w:t xml:space="preserve">%s</w:t></w:r></w:p>' % esc(caption))
    def save(self, out):
        doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
               '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
               'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
               'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
               'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
               'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
               '<w:body>' + ''.join(self.body) +
               '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134"/></w:sectPr>'
               '</w:body></w:document>')
        styles = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                  '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                  '<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Microsoft YaHei" w:hAnsi="Microsoft YaHei" w:eastAsia="Microsoft YaHei"/><w:sz w:val="21"/></w:rPr></w:rPrDefault></w:docDefaults>'
                  '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:rPr><w:rFonts w:ascii="Microsoft YaHei" w:hAnsi="Microsoft YaHei" w:eastAsia="Microsoft YaHei"/><w:sz w:val="21"/></w:rPr></w:style>'
                  '<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:before="320" w:after="160"/><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:sz w:val="34"/><w:color w:val="5B21B6"/></w:rPr></w:style>'
                  '<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:before="260" w:after="120"/><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/><w:sz w:val="27"/><w:color w:val="1F2937"/></w:rPr></w:style>'
                  '<w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:before="200" w:after="100"/><w:outlineLvl w:val="2"/></w:pPr><w:rPr><w:b/><w:sz w:val="23"/><w:color w:val="374151"/></w:rPr></w:style>'
                  '<w:style w:type="paragraph" w:styleId="Caption"><w:name w:val="caption"/><w:basedOn w:val="Normal"/><w:rPr><w:sz w:val="17"/><w:color w:val="6B7280"/></w:rPr></w:style>'
                  '<w:style w:type="paragraph" w:styleId="Code"><w:name w:val="Code"/><w:basedOn w:val="Normal"/><w:pPr><w:shd w:val="clear" w:color="auto" w:fill="F4F5FA"/><w:spacing w:after="0"/><w:ind w:left="200"/></w:pPr><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="19"/></w:rPr></w:style>'
                  '<w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/></w:style>'
                  '</w:styles>')
        ct = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
              '<Default Extension="xml" ContentType="application/xml"/>']
        for ext in sorted(set(os.path.splitext(n)[1][1:] for n, _ in self.media)):
            mime = 'image/png' if ext == 'png' else ('image/jpeg' if ext in ('jpg', 'jpeg') else 'application/octet-stream')
            ct.append('<Default Extension="%s" ContentType="%s"/>' % (ext, mime))
        ct.append('<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>')
        ct.append('<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>')
        ct.append('</Types>')
        rels = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>',
                '</Relationships>']
        drels = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
                 '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>']
        for rid, tgt in self.rels:
            drels.append('<Relationship Id="%s" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="%s"/>' % (rid, tgt))
        drels.append('</Relationships>')
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr('[Content_Types].xml', ''.join(ct))
            z.writestr('_rels/.rels', ''.join(rels))
            z.writestr('word/_rels/document.xml.rels', ''.join(drels))
            z.writestr('word/document.xml', doc)
            z.writestr('word/styles.xml', styles)
            for name, data in self.media:
                z.writestr('word/media/' + name, data)
        return os.path.getsize(out)

def runs(text, base=''):
    out = []
    for p in re.split(r'(\*\*[^*]+\*\*|`[^`]+`)', text):
        if not p: continue
        if p.startswith('**') and p.endswith('**'):
            out.append('<w:r><w:rPr>' + base + '<w:b/></w:rPr><w:t xml:space="preserve">' + esc(p[2:-2]) + '</w:t></w:r>')
        elif p.startswith('`') and p.endswith('`'):
            out.append('<w:r><w:rPr>' + base + '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:color w:val="B45309"/></w:rPr><w:t xml:space="preserve">' + esc(p[1:-1]) + '</w:t></w:r>')
        else:
            out.append('<w:r><w:rPr>' + base + '</w:rPr><w:t xml:space="preserve">' + esc(p) + '</w:t></w:r>')
    return ''.join(out)

def render(dx, md, base_dir=''):
    lines = md.split(chr(10))
    i = 0
    while i < len(lines):
        l = lines[i]
        im = re.match(r'^!\[(.*?)\]\((.*?)\)(?:\s*\{(.*)\})?\s*$', l)
        if im:
            path = os.path.join(base_dir, im.group(2).replace('/', os.sep)) if base_dir else im.group(2)
            w = float(im.group(3)) if im.group(3) else 2.5
            dx.add_image(path, w, im.group(1) or None)
            i += 1
            continue
        if l.startswith('```'):
            i += 1
            while i < len(lines) and not lines[i].startswith('```'):
                dx.body.append('<w:p><w:pPr><w:pStyle w:val="Code"/></w:pPr>' + runs(lines[i]) + '</w:p>')
                i += 1
            i += 1
            dx.body.append('<w:p><w:pPr><w:spacing w:after="80"/></w:pPr></w:p>')
            continue
        if l.startswith('|') and i + 1 < len(lines) and set(lines[i+1].replace('|', '').replace(' ', '')) <= set('-:'):
            rows = [[c.strip() for c in l.strip().strip('|').split('|')]]
            i += 2
            while i < len(lines) and lines[i].startswith('|'):
                rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')]); i += 1
            dx.body.append(table_xml(rows))
            continue
        if l.startswith('# '):
            dx.body.append('<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr>' + runs(l[2:]) + '</w:p>')
        elif l.startswith('## '):
            dx.body.append('<w:p><w:pPr><w:pStyle w:val="Heading2"/></w:pPr>' + runs(l[3:]) + '</w:p>')
        elif l.startswith('### '):
            dx.body.append('<w:p><w:pPr><w:pStyle w:val="Heading3"/></w:pPr>' + runs(l[4:]) + '</w:p>')
        elif l.startswith('- '):
            dx.body.append('<w:p><w:pPr><w:ind w:left="360"/><w:spacing w:after="60"/></w:pPr>' + runs('• ' + l[2:]) + '</w:p>')
        elif re.match(r'^\d+\. ', l):
            dx.body.append('<w:p><w:pPr><w:ind w:left="360"/><w:spacing w:after="60"/></w:pPr>' + runs(l) + '</w:p>')
        elif l.startswith('> '):
            dx.body.append('<w:p><w:pPr><w:ind w:left="360"/><w:spacing w:after="100"/><w:pBdr><w:left w:val="single" w:sz="18" w:space="6" w:color="8B5CF6"/></w:pBdr></w:pPr>' + runs(l[2:], '<w:i/><w:color w:val="4B5563"/>') + '</w:p>')
        elif l.strip() == '':
            pass
        else:
            dx.body.append('<w:p><w:pPr><w:spacing w:after="120"/></w:pPr>' + runs(l) + '</w:p>')
        i += 1

def table_xml(rows):
    x = ['<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="9360" w:type="dxa"/><w:tblLayout w:type="fixed"/><w:tblBorders>' +
         ''.join(['<w:%s w:val="single" w:sz="4" w:space="0" w:color="C9CEDB"/>' % b for b in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']]) +
         '</w:tblBorders></w:tblPr>']
    ncols = max(len(r) for r in rows)
    colw = max(1200, 9360 // max(1, ncols))
    for i, r in enumerate(rows):
        x.append('<w:tr>')
        for c in r:
            shd = '<w:shd w:val="clear" w:color="auto" w:fill="EEF0F8"/>' if i == 0 else ''
            x.append('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>' % colw + shd + '<w:vAlign w:val="center"/></w:tcPr>' +
                     '<w:p><w:pPr><w:spacing w:after="40"/></w:pPr>' + runs(c, '<w:b/>' if i == 0 else '') + '</w:p></w:tc>')
        x.append('</w:tr>')
    x.append('</w:tbl><w:p><w:pPr><w:spacing w:after="80"/></w:pPr></w:p>')
    return ''.join(x)

if __name__ == '__main__':
    import sys
    src, out, base = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else '')
    dx = Docx()
    render(dx, io.open(src, encoding='utf-8').read(), base)
    print('docx:', out, dx.save(out), 'bytes |', len(dx.body), 'blocks |', len(dx.media), 'images')
