"""Faz o mapa de vias de uma região: python faz.py entrada.osm.pbf saida.pmtiles "Nome" [--ohm]

Cada azulejo (nível 10) é uma lista JSON de vias:
  [número, estado, tipo, serviço, nível, km/h, bitola, [lat, lon, diferenças…], texto, 1 se for de alta velocidade]
estado: 0 em uso, 1 em construção, 2 planeada, 3 desativada, 4 sem carris, 5 demolida. As coordenadas são graus × 1e6.
Uma via que passa por vários azulejos vai inteira em todos; quem lê junta-as pelo número.
Com --ohm lê o OpenHistoricalMap e guarda só as linhas que já acabaram.
"""
import gzip, json, math, os, re, sys, time
import osmium
from pmtiles.tile import Compression, TileType, zxy_to_tileid
from pmtiles.writer import Writer

Z = 10
TIPOS = ('rail', 'light_rail', 'subway', 'narrow_gauge', 'tram', 'monorail', 'funicular')
ESTADOS = {'construction': 1, 'proposed': 2, 'planned': 2, 'disused': 3, 'abandoned': 4, 'razed': 5, 'dismantled': 5, 'demolished': 5}


def estado(t):
    """(estado, tipo) de uma via, ou None se não for de comboios."""
    r = t.get('railway')
    if r in TIPOS:
        return 0, r
    for k, n in ESTADOS.items():
        tipo = t.get(f'{k}:railway') or (t.get(k) if r == k else None)
        if tipo in TIPOS:
            return n, tipo
        if r == k and n >= 3 and tipo is None:  # muita via antiga só diz que está desativada
            return n, 'rail'
    return None


def inteiro(v):
    m = re.match(r'\s*(-?\d+)', v or '')
    return int(m[1]) if m else 0


def vmax(v):
    n = inteiro(v)
    return round(n * 1.609344) if 'mph' in (v or '') else n


def nivel(t):
    return inteiro(t.get('layer')) or (-1 if t.get('tunnel', 'no') != 'no' else 1 if t.get('bridge', 'no') != 'no' else 0)


def alta(t):
    return any(t.get(k) == 'yes' for k in ('highspeed', *(f'{e}:highspeed' for e in ESTADOS)))


def azulejo(lat, lon):
    n = 1 << Z
    s = math.asinh(math.tan(math.radians(max(-85, min(85, lat)))))
    return min(n - 1, int((lon + 180) / 360 * n)), min(n - 1, int((1 - s / math.pi) / 2 * n))


def le(entrada, ohm):
    az, caixa, conta = {}, [90, 180, -90, -180], [0] * 6
    for w in osmium.FileProcessor(entrada, osmium.osm.NODE | osmium.osm.WAY).with_locations():
        if not w.is_way():
            continue
        t = {x.k: x.v for x in w.tags}
        e = estado(t)
        if not e:
            continue
        if ohm:
            if not t.get('end_date'):
                continue
            e = 5, e[1]
        p = [(n.lat, n.lon) for n in w.nodes if n.location.valid()]
        if len(p) < 2:
            continue
        cs, a, b = [], 0, 0
        for la, lo in p:
            y, x = round(la * 1e6), round(lo * 1e6)
            cs += [y - a, x - b]
            a, b = y, x
        nome = t.get('name') or t.get('ref') or ''
        if ohm:
            nome = f"{nome} ({t.get('start_date', '')[:4]}–{t['end_date'][:4]})".strip()
        v = [w.id, e[0], TIPOS.index(e[1]), t.get('service', ''), nivel(t), vmax(t.get('maxspeed')), t.get('gauge', ''), cs]
        if e[0] and nome:
            v.append(nome[:80])
        if alta(t):
            v += [''] * (9 - len(v)) + [1]
        s = json.dumps(v, ensure_ascii=False, separators=(',', ':'))
        for k in {azulejo(*q) for q in p}:
            az.setdefault(k, []).append(s)
        conta[e[0]] += 1
        las, los = [q[0] for q in p], [q[1] for q in p]
        caixa = [min(caixa[0], *las), min(caixa[1], *los), max(caixa[2], *las), max(caixa[3], *los)]
    return az, caixa, conta


def main(entrada, saida, nome, ohm=False):
    data = os.environ.get('DATA', '')[:10] or time.strftime('%Y-%m-%d')
    az, caixa, conta = le(entrada, ohm)
    if not az:
        print(f'{nome}: sem vias')
        return
    with open(saida, 'wb') as f:
        w = Writer(f)
        for i, k in sorted((zxy_to_tileid(Z, x, y), (x, y)) for x, y in az):
            w.write_tile(i, gzip.compress(('[' + ','.join(az[k]) + ']').encode(), 9, mtime=0))
        info = {'marcha': 1, 'nome': nome, 'data': data, 'conta': conta, 'caixa': [round(c, 5) for c in caixa],
                'atrib': 'OpenHistoricalMap' if ohm else '© contribuidores do OpenStreetMap, ODbL'}
        g = [int(c * 1e7) for c in caixa]
        w.finalize({'tile_type': TileType.UNKNOWN, 'tile_compression': Compression.GZIP, 'min_zoom': Z, 'max_zoom': Z, 'min_lon_e7': g[1], 'min_lat_e7': g[0], 'max_lon_e7': g[3], 'max_lat_e7': g[2], 'center_zoom': Z, 'center_lon_e7': (g[1] + g[3]) // 2, 'center_lat_e7': (g[0] + g[2]) // 2}, info)
    with open(saida.replace('.pmtiles', '.json'), 'w', encoding='utf8') as f:
        json.dump(info, f, ensure_ascii=False)
    print(f'{nome}: {sum(conta)} vias, {len(az)} azulejos, dados de {data or "?"}')


def confere():
    assert estado({'railway': 'rail', 'disused:railway': 'tram'}) == (0, 'rail')
    assert estado({'railway': 'construction', 'construction': 'subway'}) == (1, 'subway')
    assert estado({'railway': 'proposed', 'proposed': 'rail'}) == (2, 'rail')
    assert estado({'abandoned:railway': 'rail', 'highway': 'cycleway'}) == (4, 'rail')
    assert estado({'railway': 'razed'}) == (5, 'rail') and estado({'railway': 'platform'}) is None and estado({'railway': 'construction'}) is None
    assert alta({'highspeed': 'yes'}) and alta({'proposed:highspeed': 'yes'}) and not alta({'highspeed': 'no'})
    assert azulejo(48.8566, 2.3522) == (518, 352) and vmax('60 mph') == 97 and nivel({'tunnel': 'yes'}) == -1 and nivel({'layer': '-3'}) == -3


if __name__ == '__main__':
    confere()
    a = [x for x in sys.argv[1:] if x != '--ohm']
    if a:
        main(*a, ohm='--ohm' in sys.argv)
