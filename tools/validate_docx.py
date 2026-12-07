import zipfile, re, sys
from xml.etree import ElementTree as ET

def check(path):
    print('=== ' + path)
    z = zipfile.ZipFile(path)
    bad = z.testzip()
    print('  zip integrity:', 'OK' if bad is None else 'BAD ' + str(bad))
    names = z.namelist()
    # 1) all xml parts well-formed
    nxml = 0
    for n in names:
        if n.endswith('.xml') or n.endswith('.rels'):
            try:
                ET.fromstring(z.read(n)); nxml += 1
            except Exception as e:
                print('  XML FAIL', n, e); sys.exit(1)
    print('  xml parts well-formed:', nxml)
    # 2) content types cover every part
    ct = z.read('[Content_Types].xml').decode('utf8')
    defaults = set(re.findall(r'Extension="([^"]+)"', ct))
    overrides = set(re.findall(r'PartName="([^"]+)"', ct))
    miss = []
    for n in names:
        if n == '[Content_Types].xml' or n.endswith('.rels'):
            continue
        ext = n.rsplit('.', 1)[-1].lower()
        if '/' + n in overrides:
            continue
        if ext in defaults:
            continue
        miss.append(n)
    print('  parts missing content-type:', miss if miss else 'none')
    # 3) document rels -> targets exist
    drels = z.read('word/_rels/document.xml.rels').decode('utf8')
    tgts = re.findall(r'Target="([^"]+)"', drels)
    missing = [t for t in tgts if not t.startswith('http') and ('word/' + t) not in names]
    print('  document rels:', len(tgts), '| dangling targets:', missing if missing else 'none')
    # 4) image r:embed ids all defined
    doc = z.read('word/document.xml').decode('utf8')
    embeds = set(re.findall(r'r:embed="([^"]+)"', doc))
    defined = set(re.findall(r'Id="([^"]+)"', drels))
    print('  image embeds:', len(embeds), '| undefined rIds:', sorted(embeds - defined) or 'none')
    # 5) inline extent aspect ratio vs real image
    media = [n for n in names if n.startswith('word/media/')]
    ext = re.findall(r'<wp:extent cx="(\d+)" cy="(\d+)"/>', doc)
    print('  media files:', len(media), '| inline drawings:', len(ext))
    from PIL import Image
    import io as _io
    bad_ratio = 0
    for (cx, cy), m in zip(ext, media):
        w, h = Image.open(_io.BytesIO(z.read(m))).size
        want = int(cx) * h / w
        if abs(want - int(cy)) > max(2000, int(cy) * 0.02):
            bad_ratio += 1
    print('  drawings with distorted aspect ratio:', bad_ratio)
    # 6) table geometry
    tbls = re.findall(r'<w:tbl>.*?</w:tbl>', doc, re.S)
    over = 0
    for t in tbls:
        ws = [int(x) for x in re.findall(r'<w:tcW w:w="(\d+)"', t)]
        rows = len(re.findall(r'<w:tr>', t))
        if ws and (len(ws) // max(1, rows)) * len(ws[:len(ws)//max(1,rows)]) > 9600:
            over += 1
    print('  tables:', len(tbls), '| exceeding content width:', over)
    # 7) headings present
    h1 = len(re.findall(r'w:pStyle w:val="Heading1"', doc))
    h2 = len(re.findall(r'w:pStyle w:val="Heading2"', doc))
    h3 = len(re.findall(r'w:pStyle w:val="Heading3"', doc))
    print('  headings H1/H2/H3:', h1, h2, h3)
    print('  missing-image markers:', 'YES' if '缺图' in doc else 'none')
    print()

check(r'D:\Documents\Axure_2\设计文档.docx')
check(r'D:\Documents\Axure_2\讲解稿.docx')