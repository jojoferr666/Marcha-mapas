# Marcha-mapas

Os mapas de vias que o [Marcha](https://github.com/jojoferr666/Marcha) usa em «Criar no jogo»: linhas em uso, em construção, planeadas, desativadas, sem carris e demolidas, na Europa, Rússia, China e Japão.

O GitHub refaz tudo sozinho no dia 2 de cada mês. Não há nada para instalar nem para pagar: num repositório público, as Actions e o Pages são gratuitos.

## Pôr no ar, uma vez só

1. No GitHub, cria um repositório **público** com o nome exato `Marcha-mapas`, vazio.
2. Carrega para lá tudo o que está nesta pasta, incluindo a pasta escondida `.github`. No browser: **Add file › Upload files** e arrasta tudo. Se a `.github` não aparecer, usa o GitHub Desktop.
3. **Settings › Pages › Source**: escolhe **GitHub Actions**.
4. **Actions › Fazer os mapas › Run workflow**.
5. Espera. De cada vez são uns 41 GB descarregados para as máquinas do GitHub, e não para o teu computador. Conta com umas horas.
6. No fim, abre `https://jojoferr666.github.io/Marcha-mapas/`. Tem de aparecer a lista das regiões com as datas.

No Marcha: **NIMBY Rails › Criar no jogo**, e em «De onde vêm as vias» escolhe o mapa do Marcha.

## Se alguma coisa falhar

- Uma região a vermelho não estraga as outras. Fica o mapa do mês anterior.
- **Process completed with exit code 7**: a Geofabrik recusou a ligação da máquina que o GitHub emprestou. Não é do país nem do mapa; noutra tentativa calha outra máquina.
- Para repetir só as que falharam: **Actions › Fazer os mapas › Run workflow**, põe um visto em **Só as regiões que falharam ou ainda faltam** e carrega em **Run workflow**. Não uses o **Re-run failed jobs**: a página final costuma dar erro nas repetições.
- O total tem de ficar abaixo de 1 GB, o limite do Pages. Se passar de 950 MB, a execução para e avisa.
- Para juntar ou tirar um país, muda `regioes.json`.

## O que está em cada ficheiro

| Ficheiro | Para que serve |
| --- | --- |
| `regioes.json` | A lista das regiões e de onde vêm |
| `regiao.sh` | Descarrega uma região e fica só com as vias |
| `faz.py` | Transforma as vias num ficheiro `.pmtiles`. `python3 faz.py` sem nada faz a verificação |
| `junta.py` | Junta as regiões, escreve o índice e a página |
| `.github/workflows/mapas.yml` | Diz ao GitHub quando e como fazer |

## Licenças

- Os mapas `.pmtiles` são uma base de dados derivada do [OpenStreetMap](https://www.openstreetmap.org/copyright), © contribuidores do OpenStreetMap, com licença [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Se os usares, diz de onde vêm e mantém a licença.
- As cópias por país são da [Geofabrik](https://download.geofabrik.de).
- As linhas demolidas vêm do [OpenHistoricalMap](https://www.openhistoricalmap.org/copyright).
- O código desta pasta tem licença MIT, © 2026 João Ferreira.
