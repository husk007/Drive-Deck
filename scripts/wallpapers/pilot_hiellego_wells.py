import argparse
import hashlib
from pathlib import Path
from PIL import Image, ImageDraw

SOURCE_SHA = 'f4b48368635ce42c99b80fd30751824e7812ebd5ba981782d944cbe56db596f6'
POLYGONS = [
    [(1094, 708), (1140, 708), (1156, 711), (1105, 711)],
    [(1164, 740), (1265, 740), (1284, 746), (1177, 746)],
    [(1308, 800), (1462, 799), (1524, 818), (1350, 818)],
    [(1495, 879), (1671, 878), (1671, 919), (1582, 919)],
]

def main():
    ap = argparse.ArgumentParser(description='Candidate-only conservative visible soil ownership; not root anchors or DEPTH.')
    ap.add_argument('source', type=Path)
    ap.add_argument('output', type=Path)
    a = ap.parse_args()
    if hashlib.sha256(a.source.read_bytes()).hexdigest() != SOURCE_SHA:
        raise ValueError('Wrong source: do not transfer these coordinates to another camera.')
    im = Image.open(a.source)
    im.load()
    if im.size != (1672, 941):
        raise ValueError('Wrong native canvas.')
    mask = Image.new('L', im.size)
    draw = ImageDraw.Draw(mask)
    for i, poly in enumerate(POLYGONS, 1):
        draw.polygon(poly, fill=i)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    mask.save(a.output)
    print('sha256', hashlib.sha256(a.output.read_bytes()).hexdigest())
    print('pixel counts', mask.histogram()[:5])

if __name__ == '__main__':
    main()
