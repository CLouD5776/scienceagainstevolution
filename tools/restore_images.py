"""Rebuild lost article pictures from PDFs already in this repository.

153 files in images/ were saved Wayback Machine pages with picture names.
This recreates the ones whose picture survives inside a repo PDF, and writes
tools/restored_images.json as the provenance record. Every match was checked
by eye against the article text around the picture.

    pip install pymupdf pillow
    python3 tools/restore_images.py --site-dir .          # only replaces HTML fakes
    python3 tools/restore_images.py --site-dir . --force  # rebuild all
"""
import argparse, hashlib, io, json, re, zlib
from pathlib import Path
import pymupdf
from PIL import Image, ImageChops

# Pictures embedded in a readable newsletter: issue -> {figure: picture index}.
# The index counts pictures of at least 45 x 30 points, in page order.
EMBEDDED = {
 '16-8': {'g1.png':0,'g2.jpg':1}, '17-7': {'g1.jpg':0}, '18-4': {'g1.jpg':0},
 '18-10': {'g1.png':0}, '19-1': {'g1.jpg':0,'g2.jpg':1}, '19-3': {'g1.jpg':0,'g2.jpg':1},
 '19-4': {'g1.jpg':0}, '19-5': {'g1.jpg':0}, '19-7': {'g1.jpg':0}, '20-4': {'g1.jpg':0},
 '20-5': {'g1.jpg':0}, '20-12': {'g1.jpg':1,'g2.jpg':0,'g3.jpg':2},
 '21-1': {'g1.jpg':0}, '21-4': {'g1.jpg':0,'g2.jpg':1,'g3.jpg':2}, '21-6': {'g1.jpg':0},
 '21-7': {'g1.jpg':0,'g2.jpg':1}, '21-11': {'g1.jpg':0}, '22-2': {'g1.jpg':0},
 '22-5': {'g2.jpg':0,'g3.jpg':1}, '22-6': {'g1.jpg':0}, '22-7': {'g1.jpg':0},
 '22-9': {'g1.jpg':1}, '22-11': {'g1.jpg':0}, '22-12': {'g1.jpg':0}, '23-2': {'g3.png':0},
 '23-3': {'g1.png':0,'g2.png':1,'g3.png':2,'g4.png':3,'g5.png':4},
 '23-4': {'g1.png':0,'g2.jpg':1}, '23-5': {'g2.jpg':0},
 '23-12': {'g1.jpg':0,'g2.jpg':1,'g3.jpg':2,'g4.jpg':3,'g5.jpg':4,'g6.jpg':5},
 '24-1': {'g1.png':0,'g2.jpg':1}, '24-3': {'g1.jpg':0},
 '24-4': {'g1.jpg':0,'g2.png':1,'g3.png':2,'g4.jpg':3}, '24-7': {'g1.jpg':0,'g2.jpg':1},
 '24-10': {'g1.jpg':0}, '25-1': {'g1.png':0,'g2.png':1,'g3.png':2},
 '25-3': {'g1.jpg':0,'g2.png':1,'g3.png':2}, '25-4': {'g1.png':0},
 '25-6': {'g1.gif':0,'g3.jpg':1,'g4.png':2,'g5.png':3,'g6.png':4,'g7.png':5,'g8.png':6},
 '25-7': {'g1.jpg':0,'g2.jpg':1,'g3.jpg':2}, '25-9': {'g1.jpg':0,'g2.jpg':1},
 '25-12': {'g1.png':0},
}
# Pictures whose file name belongs to a different issue from the PDF.
ELSEWHERE = {
 'images/v21i8g3.jpg': ('22-9',0),
 'images/v6i3g16.jpg': ('26-3',6), 'images/v6i3g11.png': ('26-3',7),
 'images/v6i3g12.png': ('26-3',8), 'images/v6i3g13.png': ('26-3',9),
 'images/v6i3g14.png': ('26-3',10), 'images/v6i3g15.png': ('26-3',11),
}
# Drawn or sliced figures: file, page (from 0), area in points, scale, kind.
CROPS = {
 'images/v18i4g2.png': ('vol18-4.pdf',6,(330,241,575,478),3),
 'images/v22i5g1.png': ('vol22-5.pdf',0,None,3),
 'images/v23i5g1.png': ('vol23-5.pdf',0,(330,408,575,658),3),
 'images/v23i6g1.png': ('vol23-6.pdf',0,None,3),
 'images/v25i6g2.png': ('vol25-6.pdf',2,(330,542,575,676),3),
 # The author drew a box over this one, so take it as it looks on the page.
 'images/v20i5g2.jpg': ('vol20-5.pdf',1,'picture 1',3),
 'images/v19i1g3.gif': ('vol19-1.pdf',1,(245.2,276.6,258.6,289),1/0.7776),
 'images/v19i1g2.gif': ('vol19-1.pdf',1,(84.2,328.4,228.2,341),1/0.7776),
 'images/v19i1g4.gif': ('vol19-1.pdf',1,(129.5,391.6,169.6,403),1/0.7776),
 # Reproduced by the article from the paper in its own footnote.
 'images/v19i12g1.jpg': ('denoeud-coffee-2014.pdf',2,(228,111,414,296),4),
 'images/v21i5g3.png': ('berkman-plutzer-2011.pdf',0,(219,539,460,687),4),
}
CITED = {'images/v19i12g1.jpg','images/v21i5g3.png','images/v20i1g2.jpg'}
# Complete pictures inside newsletters that were cut off while downloading.
SALVAGE = {
 'images/v21i5g1.jpg': ('21-5',(1129,1069)), 'images/v21i5g2.jpg': ('21-5',(779,350)),
 'images/v21i8g1.jpg': ('21-8',(834,1112)), 'images/v21i8g2.jpg': ('21-8',(630,799)),
 'images/v22i4g1.jpg': ('22-4',(863,1000)), 'images/v23i10g1.jpg': ('23-10',(925,1031)),
 'images/v23i11g1.jpg': ('23-11',(800,1053)), 'images/v24i2g2.jpg': ('24-2',(513,488)),
 'images/v24i2g3.jpg': ('24-2',(1184,1072)),
}

def rgb(pix):
    if pix.colorspace is None or pix.colorspace.n != 3: pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    if pix.alpha: pix = pymupdf.Pixmap(pix, 0)
    return Image.frombytes('RGB', (pix.width, pix.height), pix.samples)

def placements(doc):
    out = []
    for n, page in enumerate(doc):
        for i in page.get_image_info(xrefs=True):
            r = pymupdf.Rect(i['bbox']) & page.rect
            if r.width >= 45 and r.height >= 30: out.append((n, r, i['xref']))
    return out

def trim(im, pad=6):
    box = ImageChops.difference(im, Image.new('RGB', im.size, 'white')).convert('L').point(lambda v: 255*(v > 12)).getbbox()
    return im.crop((max(0,box[0]-pad), max(0,box[1]-pad), min(im.width,box[2]+pad), min(im.height,box[3]+pad)))

def column_gap(page):
    """Largest text-free area of the left column (where a drawn figure sits)."""
    b = sorted((x[1], x[3]) for x in page.get_text('blocks') if x[0] < 300 and x[4].strip() and x[1] > 190)
    gap = max(zip(b, b[1:]), key=lambda p: p[1][0]-p[0][1])
    return (40, gap[0][1]+1, 310, gap[1][0]-1)

def salvage(path, size):
    """Read one whole picture straight from a PDF whose index is missing."""
    b = path.read_bytes()
    for m in re.finditer(rb'<<((?:(?!endobj).){0,400}?/Subtype/Image(?:(?!endobj).){0,400}?)>>stream\r?\n', b, re.S):
        d = m[1]; num = lambda k: int(re.search(rb'/'+k+rb' (\d+)', d)[1])
        if (num(b'Width'), num(b'Height')) != size: continue
        raw = b[m.end():m.end()+num(b'Length')]
        if len(raw) < num(b'Length'): raise ValueError('picture is cut off')
        if b'DeviceCMYK' not in d:
            # Black text table; its palette is lost, index 0 is the white paper.
            im = Image.frombytes('L', size, zlib.decompress(raw))
            return im.point(lambda v: 255 if v < 40 else max(0, 255-int((v-40)*1.6))).convert('RGB')
        w, h = size; c = b'q %d 0 0 %d 0 0 cm /I Do Q' % size
        objs = [b'<</Type/Catalog/Pages 2 0 R>>', b'<</Type/Pages/Count 1/Kids[3 0 R]>>',
                b'<</Type/Page/Parent 2 0 R/MediaBox[0 0 %d %d]/Contents 5 0 R/Resources<</XObject<</I 4 0 R>>>>>>' % size,
                b'<<'+d+b'>>stream\n'+raw+b'\nendstream', b'<</Length %d>>stream\n' % len(c)+c+b'\nendstream']
        out = b'%PDF-1.5\n'; off = []
        for i, o in enumerate(objs, 1): off.append(len(out)); out += b'%d 0 obj' % i + o + b'\nendobj\n'
        x = len(out)
        out += b'xref\n0 6\n0000000000 65535 f \n' + b''.join(b'%010d 00000 n \n' % o for o in off)
        out += b'trailer<</Size 6/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF' % x
        return rgb(pymupdf.open('pdf', out)[0].get_pixmap())
    raise ValueError(f'{size} not found in {path.name}')

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--site-dir', required=True); ap.add_argument('--force', action='store_true')
    a = ap.parse_args(); root = Path(a.site_dir); made = {}
    def pdf(k): return f'vol{k}.pdf'
    jobs = dict(ELSEWHERE)
    for k, figs in EMBEDDED.items():
        for g, i in figs.items(): jobs['images/v%si%s%s' % (*k.split('-'), g)] = (k, i)
    cache = {}
    for name, (k, i) in jobs.items():
        if k not in cache: d = pymupdf.open(root/pdf(k)); cache[k] = d, placements(d)
        d, pl = cache[k]; n, r, x = pl[i]
        im = rgb(pymupdf.Pixmap(d, x)); mask = d.extract_image(x).get('smask')
        if mask:  # transparent picture: put it on white paper
            m = pymupdf.Pixmap(d, mask); m = Image.frombytes('L', (m.width, m.height), m.samples).resize(im.size)
            im = Image.composite(im, Image.new('RGB', im.size, 'white'), m)
        made[name] = (im, {'source': pdf(k), 'page': n+1, 'method': 'embedded picture'})
    for name, (f, n, area, scale) in CROPS.items():
        page = pymupdf.open(root/f)[n]; area = area or column_gap(page)
        if area == 'picture 1': area = placements(page.parent)[1][1]
        im = rgb(page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), clip=pymupdf.Rect(area)))
        if scale > 2 and f.startswith('vol') and name != 'images/v20i5g2.jpg': im = trim(im)
        made[name] = (im, {'source': f, 'page': n+1, 'method': 'figure from the cited paper' if name in CITED else 'drawn figure, rendered from the page'})
    for name, (k, size) in SALVAGE.items():
        made[name] = (salvage(root/pdf(k), size), {'source': pdf(k), 'method': 'salvaged from cut-off PDF'})
    # v20i1e1.htm: last month's diagram "rotated 90 degrees" to read top-down like a family tree.
    made['images/v20i1g2.jpg'] = (made['images/v19i12g1.jpg'][0].rotate(-90, expand=True),
        {'source': 'denoeud-coffee-2014.pdf', 'page': 3, 'method': 'figure from the cited paper, rotated as the article describes'})
    record = {}
    for name in sorted(made):
        im, info = made[name]; p = root/name
        old = p.read_bytes()[:400].lstrip().lower() if p.exists() else b'<'
        if a.force or old.startswith(b'<'):
            b = io.BytesIO(); ext = p.suffix
            if ext == '.jpg': im.save(b, 'JPEG', quality=92, subsampling=0, optimize=True)
            elif ext == '.png': im.save(b, 'PNG', optimize=True)
            else: im.quantize(256).save(b, 'GIF')
            p.write_bytes(b.getvalue())
        record[name] = {**info, 'pixels': list(im.size), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
    (root/'tools/restored_images.json').write_text(json.dumps(record, indent=1)+'\n')
    print(len(record), 'pictures')
if __name__ == '__main__': main()
