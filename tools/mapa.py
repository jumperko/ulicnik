#!/usr/bin/env python3
"""Vyrobí mapu úsekov pre hru z výrezu OpenStreetMap: mapa.py vstup.osm.pbf vystupny_priecinok"""
import json, math, shutil, sys
from collections import defaultdict
from datetime import date
from pathlib import Path
import osmium
from shapely import wkb
from shapely.geometry import LineString, Point
from shapely.prepared import prep
from shapely.strtree import STRtree

MESTO = 'Bratislava'
MAX_LEN, MIN_LEN = 300, 15          # m: dlhší úsek rozdelím, kratší vynechám
NEAR = 150                          # m: chodník bez mena pomenujem podľa ulice najviac takto ďaleko
DY, DX = 0.01, 0.015                # veľkosť dlaždice v stupňoch (asi 1,1 km)
ROADS = {'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'pedestrian', 'service'}
PATHS = ['footway', 'path', 'steps', 'cycleway']
TYPES = ['road', *PATHS, 'pedestrian']
M, LAT0 = 111320, 48.15
KX = M * math.cos(math.radians(LAT0))
xy = lambda p: (p[1] * KX, p[0] * M)


class Load(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.ways, self.areas, self.fab = [], [], osmium.geom.WKBFactory()

    def area(self, a):
        if a.tags.get('boundary') == 'administrative' and a.tags.get('name') == MESTO:
            self.areas.append((wkb.loads(self.fab.create_multipolygon(a), hex=True), a.tags.get('admin_level')))

    def way(self, w):
        t = w.tags
        h, name = t.get('highway'), t.get('name', '')
        path = h in PATHS
        if not (path or h in ROADS) or not (name or path or h == 'pedestrian'):
            return
        if t.get('access') in ('private', 'no') or t.get('area') == 'yes' or t.get('indoor') == 'yes':
            return
        if not name and 'crossing' in (t.get('footway'), t.get('path'), t.get('cycleway')):
            return
        pts, refs = [], []
        for n in w.nodes:
            if n.location.valid() and (not refs or refs[-1] != n.ref):
                refs.append(n.ref); pts.append((n.lat, n.lon))
        if len(pts) > 1:
            self.ways.append(dict(name=name, type=h if path or h == 'pedestrian' else 'road', road=not path, refs=refs, pts=pts))


def cut_line(pts, n):
    """Rozdelí čiaru na n rovnako dlhých dielov."""
    if n == 1:
        return [pts]
    d = [0]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + math.dist(xy(a), xy(b)))
    step, out, cur, k = d[-1] / n, [], [pts[0]], 1
    for i in range(1, len(pts)):
        while k < n and d[i] > k * step:
            f = (k * step - d[i - 1]) / (d[i] - d[i - 1])
            p = tuple(pts[i - 1][c] + (pts[i][c] - pts[i - 1][c]) * f for c in (0, 1))
            out.append(cur + [p]); cur = [p]; k += 1
        cur.append(pts[i])
    return out + [cur]


def segments(ways):
    """Úseky medzi križovatkami. Cesty delia len iné cesty, chodníky čokoľvek, čo sa ich dotkne."""
    deg, tags = (defaultdict(int), defaultdict(int)), (defaultdict(set), defaultdict(set))
    for w in ways:
        last = len(w['refs']) - 1
        for i, r in enumerate(w['refs']):
            for k in ((0, 1) if w['road'] else (1,)):
                deg[k][r] += 2 if 0 < i < last else 1
                tags[k][r].add((w['road'], w['name']))
    cut = lambda w, r: deg[0 if w['road'] else 1][r] > 2 or len(tags[0 if w['road'] else 1][r]) > 1
    pieces, ends = [], defaultdict(list)
    for w in ways:
        a = 0
        for i in range(1, len(w['refs'])):
            if i == len(w['refs']) - 1 or cut(w, w['refs'][i]):
                pieces.append((w, w['refs'][a:i + 1], w['pts'][a:i + 1])); a = i
    for i, (w, refs, _) in enumerate(pieces):
        for r in (refs[0], refs[-1]):
            if not cut(w, r):
                ends[w['road'], r].append(i)
    used = set()
    for i, (w, refs, pts) in enumerate(pieces):
        if i in used:
            continue
        used.add(i)
        refs, pts = list(refs), list(pts)
        for _ in range(2):
            while (nx := next((j for j in ends.get((w['road'], refs[-1]), ()) if j not in used), None)) is not None:
                used.add(nx)
                r2, p2 = pieces[nx][1], pieces[nx][2]
                if r2[0] != refs[-1]:
                    r2, p2 = r2[::-1], p2[::-1]
                refs += r2[1:]; pts += p2[1:]
            refs.reverse(); pts.reverse()
        length = LineString([xy(p) for p in pts]).length
        if length < MIN_LEN:
            continue
        n = math.ceil(length / MAX_LEN)
        for part in cut_line(pts, n):
            yield dict(name=w['name'], type=w['type'], road=w['road'], pts=part, line=LineString([xy(p) for p in part]))


def main(src, dst):
    h = Load()
    h.apply_file(src, locations=True)
    assert h.areas, f'Hranica mesta {MESTO} sa v dátach nenašla'
    print('hranice:', [(lvl, round(a.area, 4)) for a, lvl in h.areas], 'ciest:', len(h.ways))
    city = max((a for a, _ in h.areas), key=lambda a: a.area)
    inside = prep(city)
    segs = [s for s in segments(h.ways) if inside.contains(Point(*(s['line'].interpolate(.5, normalized=True).x / KX, s['line'].interpolate(.5, normalized=True).y / M)))]
    roads = [s for s in segs if s['road'] and s['name']]
    tree = STRtree([s['line'] for s in roads])
    streets, tiles, total = defaultdict(float), defaultdict(list), 0
    for i, s in enumerate(segs):
        L = s['line'].length
        total += L
        near = ''
        if s['name']:
            streets[s['name']] += L
        elif roads:
            mid = s['line'].interpolate(.5, normalized=True)
            r = roads[tree.nearest(mid)]
            near = r['name'] if r['line'].distance(mid) <= NEAR else ''
        flat, a, b = [], 0, 0
        for p in s['pts']:
            y, x = round(p[0] * 1e6), round(p[1] * 1e6)
            flat += [y - a, x - b]; a, b = y, x
        m = s['line'].interpolate(.5, normalized=True)
        key = f"{math.floor(m.y / M / DY)}_{math.floor(m.x / KX / DX)}"
        tiles[key].append([i + 1, s['name'], TYPES.index(s['type']), near, flat])
    dst = Path(dst)
    shutil.rmtree(dst, ignore_errors=True)
    (dst / 't').mkdir(parents=True)
    dump = lambda f, o: f.write_text(json.dumps(o, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    for k, v in tiles.items():
        dump(dst / 't' / f'{k}.json', v)
    dump(dst / 'index.json', dict(date=str(date.today()), total=round(total), count=len(segs), types=TYPES, tiles=sorted(tiles), streets={k: round(v) for k, v in sorted(streets.items())}))
    size = sorted((f.stat().st_size for f in dst.rglob('*.json')), reverse=True)
    print(f'úsekov {len(segs)}, ulíc {len(streets)}, {total / 1000:.0f} km, dlaždíc {len(tiles)}, spolu {sum(size) / 1e6:.1f} MB, najväčšia {size[0] / 1e3:.0f} kB')


main(*sys.argv[1:3])
