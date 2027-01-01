"""Junta os mapas das regiões num só site: python junta.py pasta endereço-do-site

Uma região que tenha falhado desta vez fica com o ficheiro que já estava no site.
"""
import json, os, sys, urllib.request

LIMITE = 950_000_000  # o GitHub Pages aceita até 1 GB


def busca(url):
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read()


def main(pasta, site):
    velho, mal, so = {}, [], os.environ.get('SO') == 'true'  # so: esta vez só se tentaram as que faltavam
    try:
        ind = json.loads(busca(f'{site}/indice.json'))
        velho, mal = {x['f']: x for x in ind['regioes']}, ind.get('falharam', [])
    except Exception as e:
        print('Ainda não há mapas no site:', e)
    if so and not velho:
        sys.exit('Não consegui ler os mapas que já estão na página. Parei, para não os perder.')
    regioes, falharam, total = [], [], 0
    for r in json.load(open('regioes.json', encoding='utf8')):
        p, j = f"{pasta}/{r['f']}.pmtiles", f"{pasta}/{r['f']}.json"
        if os.path.exists(p):
            info = json.load(open(j, encoding='utf8'))
            os.remove(j)
        elif so and r['f'] in velho and r['f'] not in mal:
            open(p, 'wb').write(busca(f"{site}/{r['f']}.pmtiles"))
            info = velho[r['f']]
        elif r['f'] in velho:
            falharam.append(r['f'])
            try:
                open(p, 'wb').write(busca(f"{site}/{r['f']}.pmtiles"))
            except Exception as e:
                print(r['nome'], 'falhou, e o ficheiro antigo também:', e)
                continue
            info = velho[r['f']]
            print(r['nome'], 'falhou: fica o de', info['data'])
        else:
            falharam.append(r['f'])
            print(r['nome'], 'falhou e ainda não havia nenhum')
            continue
        n = os.path.getsize(p)
        total += n
        regioes.append({'f': r['f'], 'nome': r['nome'], 'data': info['data'], 'caixa': info['caixa'], 'conta': info['conta'], 'bytes': n})
    if not regioes:
        sys.exit('Nenhuma região ficou feita.')
    if total > LIMITE:
        sys.exit(f'São {total / 1e6:.0f} MB, e o GitHub Pages só aceita 1 GB. Tira regiões de regioes.json.')
    ind = {'marcha': 1, 'regioes': regioes, 'falharam': falharam}
    json.dump(ind, open(f'{pasta}/indice.json', 'w', encoding='utf8'), ensure_ascii=False)
    li = ''.join(f"<tr><td>{r['nome']}</td><td>{r['data']}</td><td>{sum(r['conta'])}</td><td>{r['bytes'] / 1e6:.1f}</td></tr>" for r in regioes)
    open(f'{pasta}/index.html', 'w', encoding='utf8').write(f'<!doctype html><html lang="pt"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Mapas do Marcha</title><style>body{{font:16px/1.5 system-ui;max-width:46rem;margin:2rem auto;padding:0 1rem}}td,th{{padding:.2rem 1rem .2rem 0;text-align:left}}</style><h1>Mapas do Marcha</h1><p>Vias de comboios para o <a href="https://jojoferr666.github.io/Marcha/">Marcha</a>. Dados © contribuidores do <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>, licença ODbL, pelos extratos da Geofabrik. As linhas que já não existem vêm do <a href="https://www.openhistoricalmap.org/">OpenHistoricalMap</a>.</p><table><tr><th>Região</th><th>Dados de</th><th>Vias</th><th>MB</th></tr>{li}</table></html>')
    print(f'{len(regioes)} regiões, {total / 1e6:.1f} MB')


main(*sys.argv[1:])
