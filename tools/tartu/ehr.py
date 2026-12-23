"""What the country's building register (Ehitisregister, livekluster.ehr.ee, open to all) says of a city's houses, into its ehr.json.gz
(frame.py OWN) for houses.py (23 Dec 2026, Martin allowed the site: the year, the storeys and above all what a wall is finished with).
The Land Board's house (etak.json) has the register's number in ehr_gid. A hundred houses
a question; what a run has fetched stays in $TT/ehr, a file a house, so it can be stopped and started again.

    CITY=rapla TT=/tmp/rt python3 tools/tartu/ehr.py get          (two minutes for 4,000 houses)
    CITY=rapla TT=/tmp/rt python3 tools/tartu/ehr.py pack [show]  (the file; show: what the register's words are and how often)

The file: {number: [year first used, storeys, use code, [the wall's finish], [the wall], [the roofing]]}, 0 where it is not said; a year the
register only presumes (its fillers: 1999, 1977, 1947) under nought, never to be trusted; the last three in the register's own words. Nothing of anybody who owns or lives in a house is kept."""

import gzip
import json
import os
import sys
import time
from collections import Counter
import requests
from frame import OWN, TT, etak

URL = 'https://livekluster.ehr.ee/api/building/v2/buildingsData'
KEPT = ('ehitiseAndmed', 'ehitisePohiandmed', 'ehitiseTehnilisedNaitajad')  # (of an answer's 45 KB: Tallinn's 67,000 houses would be 3 GB)
STUFF = ('KONS_VALISV', 'KONS_VSEIN', 'KONS_KATUS')  # (what a wall is finished with, what it is, what lies on the roof)


def numbers():
    """The houses' numbers, the dwellings and the big ones first."""
    q = [(h['tyyp'] == '20', str(h['ehr_gid']).split('-')[0]) for h in etak() if h.get('ehr_gid')]
    return list(dict.fromkeys(n for _, n in sorted(q)))


def get():
    """A hundred houses a question, a question every 0.7 s; an answer is the houses in the order the register likes."""
    d = os.path.join(TT, 'ehr')
    os.makedirs(d, exist_ok=True)
    want = [n for n in numbers() if not os.path.exists(f'{d}/{n}.json')]
    print(len(want), 'to ask', flush=True)
    s, t0, got = requests.Session(), time.time(), 0
    for i in range(0, len(want), 100):
        for wait in (0, 3, 10, 30):
            time.sleep(0.7 + wait)
            try:
                r = s.post(URL, json={'ehrCodes': want[i:i + 100]}, timeout=120)
            except requests.RequestException as e:
                print('  ', type(e).__name__, flush=True)
                continue
            if r.status_code == 429:
                w = int(r.headers.get('retry-after') or 60)
                print('   the site wants', w, 's of rest', flush=True)
                time.sleep(w + 1)
            elif r.ok:
                break
        else:
            sys.exit('no answer; start it again later, what came is kept')
        for h in r.json():
            n = str(((h.get('ehitis') or {}).get('ehitiseAndmed') or {}).get('ehrKood') or '')
            if n.isdigit():
                with open(f'{d}/{n}.t', 'w') as f:
                    json.dump({'ehitis': {k: h['ehitis'].get(k) for k in KEPT}}, f, ensure_ascii=False)
                os.replace(f.name, f'{d}/{n}.json')
                got += 1
        if i % 1000 == 0:
            print(got, 'houses', round(time.time() - t0), 's', flush=True)
    print(got, 'of', len(want), 'known to it')


def said(n):
    """One house's row, or None where the register has no such house."""
    try:
        h = json.load(open(os.path.join(TT, 'ehr', n + '.json')))['ehitis']
        a, b = h.get('ehitiseAndmed') or {}, h.get('ehitisePohiandmed') or {}
        parts = (h.get('ehitiseTehnilisedNaitajad') or {}).get('tehnilineNaitaja') or []
    except (FileNotFoundError, KeyError, TypeError, AttributeError, ValueError):
        return None
    y = str(a.get('esmaneKasutus') or '')[:4]
    use = str(a.get('kaosKood') or a.get('kaosIdPeamine') or '')
    y = int(y) if y.isdigit() and 1700 < int(y) < 2030 else 0
    row = [-y if str(b.get('oletuslik')) == '1' else y, int(b.get('maxKorrusteArv') or 0), int(use) if use.isdigit() else 0]
    for k in STUFF:
        w = []
        for q in parts:
            if q.get('klKood') == k:
                s = (q.get('lisavaartus') or '' if q.get('nimetus') == 'muu' else q.get('nimetus') or '').split('/90/')[-1].strip().lower()
                if s and s not in w and s != 'puudub':
                    w.append(s)
        row.append(w)
    return row


def pack(show):
    out = {n: r for n, r in ((n, said(n)) for n in numbers()) if r}
    f = os.path.join(OWN, 'ehr.json.gz')
    with open(f, 'wb') as h:
        h.write(gzip.compress(json.dumps(out, ensure_ascii=False, separators=(',', ':')).encode(), 9, mtime=0))
    print(len(out), 'houses', os.path.getsize(f) // 1024, 'KB;', sum(r[0] > 0 for r in out.values()), 'with a sure year,', sum(bool(r[3]) for r in out.values()), 'with a finish')
    for i, k in enumerate(STUFF) if show else ():
        print(k, Counter(w for r in out.values() for w in r[3 + i]).most_common(60))


if __name__ == '__main__':
    get() if sys.argv[1] == 'get' else pack('show' in sys.argv)
