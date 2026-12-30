"""Pixel-width line and page breaking for translated text.
Source text may contain <8> (forced line break) and <6><7> (forced page break); everything else flows."""
import re, enc
TOKEN = re.compile(r'<\d(?::\d+)?>')

def lines(par, w, names):
    out = []; cur = ''
    for word in par.split(' '):
        t = cur + ' ' + word if cur else word
        if cur and enc.width(t, names) > w: out.append(cur); cur = word
        else: cur = t
    return out + [cur]

def wrap(t, w, first, later, names=None):
    """Return text with explicit <8> and <6><7>; first/later = rows on the first and the following pages."""
    pages = []
    for pg in t.split('<6><7>'):
        rest = [l for par in pg.split('<8>') for l in lines(par.strip(' '), w, names)]
        while rest:
            n = first if not pages else later
            if len(rest) <= n: pages.append(rest); break
            # break after the last row that ends a sentence, as long as the page keeps two rows
            k = next((k for k in range(n, 1, -1) if re.search(r'[.!?…—]["\']?$', rest[k-1])), n)
            pages.append(rest[:k]); rest = rest[k:]
    return '<6><7>'.join('<8>'.join(p) for p in pages)

def check(t, w, first, later, names=None):
    """Problems of an already broken text."""
    bad = []
    for i, p in enumerate(t.split('<7>')):
        L = p.replace('<6>', '').split('<8>')
        if len(L) > (first if i == 0 else later): bad.append(f'page {i+1}: {len(L)} rows')
        bad += [f'{enc.width(l, names)}px > {w}: {l}' for l in L if enc.width(l, names) > w]
    return bad
