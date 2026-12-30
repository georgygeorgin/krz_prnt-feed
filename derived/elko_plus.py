#!/usr/bin/env python3
"""ELKO feed + <category_brand> ("Category / Brand").

Reads our own ELKO feed (built on the Oracle server, it has the ELKO token and the
whitelisted IP) and writes the same XML with one extra tag per product. Nothing else
changes. Usage: elko_plus.py SRC_URL OUT_FILE
"""
import os, re, sys, time, urllib.request

src, out = sys.argv[1], sys.argv[2]
req = urllib.request.Request(src, headers={'User-Agent': 'krz-feed'})
# The Oracle server is sometimes unreachable for a few minutes: try 3 times before giving up.
for attempt in range(1, 4):
    try:
        data = urllib.request.urlopen(req, timeout=120).read().decode('utf-8')
        break
    except OSError as e:
        print(f'attempt {attempt}: Oracle ELKO feed not reachable ({e})')
        if attempt == 3:
            sys.exit('Oracle ELKO feed not reachable, the old file stays online')
        time.sleep(120)

n_src = len(re.findall(r'<product>', data))
if n_src < 1000:
    sys.exit(f'source looks broken: only {n_src} products, not publishing')

pat = re.compile(r'(<category>(.*?)</category>(\s*)<brand>(.*?)</brand>)', re.S)
done = 0
def add(m):
    global done
    done += 1
    cat, ws, brand = m.group(2).strip(), m.group(3), m.group(4).strip()
    cb = ' / '.join(x for x in (cat, brand) if x)
    return f'{m.group(1)}{ws}<category_brand>{cb}</category_brand>'
res = pat.sub(add, data)
if done != n_src:
    sys.exit(f'category/brand pattern matched {done} of {n_src} products, not publishing')

if os.path.exists(out) and os.path.getsize(out) > 0:
    old = len(re.findall(r'<product>', open(out, encoding='utf-8').read()))
    if n_src < old * 0.5:
        sys.exit(f'new feed has {n_src} products, old one {old}: not publishing')
tmp = out + '.tmp'
open(tmp, 'w', encoding='utf-8').write(res)
os.replace(tmp, out)
print(f'ELKO plus: {n_src} products, category_brand added to {done}')
