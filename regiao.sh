#!/usr/bin/env bash
# Descarrega uma região, fica só com as vias de comboios e faz o mapa: regiao.sh ficheiro "Nome" caminho
# caminho: o da Geofabrik (europe/portugal), ohm (OpenHistoricalMap) ou um ficheiro .osm.pbf já no disco
set -euo pipefail
f=$1; nome=$2; de=$3; ohm=()
mkdir -p saida
# código 7: a Geofabrik recusa a rede desta máquina, e insistir daqui não adianta. Repete-se noutra altura, com «Só as regiões que falharam»
vai() { curl -fsSL --retry 2 --retry-delay 20 --retry-all-errors -A 'Marcha-mapas (+https://github.com/jojoferr666/Marcha-mapas)' "$@"; }
case $de in
  *.pbf) cp "$de" entrada.osm.pbf ;;
  ohm)
    desde=$(date -u -d '12 days ago' +%y%m%d)
    chave=$(vai "https://s3.amazonaws.com/planet.openhistoricalmap.org?prefix=planet/planet-&marker=planet/planet-$desde" | grep -o 'planet/planet-[0-9_]*\.osm\.pbf' | sort | tail -n1)
    vai -o entrada.osm.pbf "https://planet.openhistoricalmap.org/$chave"
    ohm=(--ohm) ;;
  *) vai -o entrada.osm.pbf "https://download.geofabrik.de/$de/$(basename "$de")-latest.osm.pbf" || vai -o entrada.osm.pbf "https://download.geofabrik.de/$de-latest.osm.pbf" ;;
esac
DATA=$(osmium fileinfo -g header.option.osmosis_replication_timestamp entrada.osm.pbf || true)
export DATA
tipos=rail,light_rail,subway,narrow_gauge,tram,monorail,funicular
osmium tags-filter --overwrite -o vias.osm.pbf entrada.osm.pbf "w/railway=$tipos,construction,proposed,planned,disused,abandoned,razed,dismantled,demolished" \
  w/construction:railway w/proposed:railway w/planned:railway w/disused:railway w/abandoned:railway w/razed:railway w/dismantled:railway w/demolished:railway
rm entrada.osm.pbf
python3 faz.py vias.osm.pbf "saida/$f.pmtiles" "$nome" ${ohm[@]+"${ohm[@]}"}
