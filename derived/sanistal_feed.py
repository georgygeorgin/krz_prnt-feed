#!/usr/bin/env python3
"""Sanistal feed in our standard format (catalog/product, same tags as ELKO).

Source: Sanistal's own XML (open URL, no IP limit). Changes:
- category = full path from PRODUCT_CATALOG, joined with " > "
- category_brand = "<path> / <MANUFACTURER_NAME>" (the split Liga asked for)
- stock "10+" (text) becomes the number 10
- empty EAN becomes "1000" + Sanistal code (Sanistal's own scheme), so the import key is never empty
Usage: sanistal_feed.py SRC_URL OUT_FILE
"""
import os, re, sys, urllib.request
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

src, out = sys.argv[1], sys.argv[2]
req = urllib.request.Request(src, headers={'User-Agent': 'krz-feed'})
raw = urllib.request.urlopen(req, timeout=300).read()
root = ET.fromstring(raw)
prods = root.findall('PRODUCT')
if len(prods) < 1000:
    sys.exit(f'source looks broken: only {len(prods)} products, not publishing')

def g(p, t):
    e = p.find(t)
    return (e.text or '').strip() if e is not None and e.text else ''

def num(s):
    m = re.search(r'\d+(?:[.,]\d+)?', s or '')
    return float(m.group(0).replace(',', '.')) if m else 0.0

lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<catalog>']
seen = set()
for p in prods:
    pid = g(p, 'SANISTAL_PID')
    if not pid or pid in seen:
        continue
    seen.add(pid)
    path = ' > '.join(x.strip() for x in g(p, 'PRODUCT_CATALOG').split('>') if x.strip())
    brand = g(p, 'MANUFACTURER_NAME')
    cb = ' / '.join(x for x in (path, brand) if x)
    # No EAN in Sanistal's file: use their own scheme "1000" + code (e.g. 1000001400050), so the
    # import key (EAN) is never empty and matches products already known under that number.
    ean = g(p, 'EAN_CODE') or ('1000' + pid)
    price = num(g(p, 'PRODUCT_PRICE'))
    stock = int(num(g(p, 'STOCK_BALANCE')))
    short, long_ = g(p, 'DESCRIPTION_SHORT'), g(p, 'DESCRIPTION_LONG')
    desc = long_ or ''
    img = ''
    e = p.find('PRODUCT_IMAGES/BASE_IMAGE')
    if e is not None and e.text:
        img = e.text.strip()
    f = [('id', pid), ('name', short), ('sku', g(p, 'MANUFACTURER_PID')),
         ('ean', ean), ('supplier_code', pid),
         ('price', f'{price:.2f}'), ('cost_price', f'{price:.2f}'), ('stock', str(stock)),
         ('category', path), ('brand', brand), ('category_brand', cb),
         ('description', desc), ('unit', g(p, 'PRODUCT_ORDER_UNIT') or 'gab.'),
         ('image', img)]
    lines.append('  <product>')
    lines += [f'    <{k}>{escape(v)}</{k}>' for k, v in f]
    lines.append('  </product>')
lines.append('</catalog>')
n = len(seen)

if os.path.exists(out) and os.path.getsize(out) > 0:
    old = len(re.findall(r'<product>', open(out, encoding='utf-8').read()))
    if n < old * 0.5:
        sys.exit(f'new feed has {n} products, old one {old}: not publishing')
tmp = out + '.tmp'
open(tmp, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
os.replace(tmp, out)
print(f'Sanistal: {n} products')
