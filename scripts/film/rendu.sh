#!/usr/bin/env bash
# Bande-annonce. À côté de ces scripts il faut : cap/ (captures 3840×2160 faites par tourne.mjs, en fr et en), les
# polices serif.ttf (Instrument Serif) et ins500.ttf (Instrument Sans), et un environnement Python v/ avec numpy et
# pillow. python musique.py d'abord. Rend toutes les images, seulement quand aucun jeu n'utilise la carte graphique. Reprend là où il s'est arrêté.
cd "$(dirname "$0")"; export IM=im; echo "$(date +%T) départ"
jeu(){ nvidia-smi --query-compute-apps=name --format=csv,noheader 2>/dev/null | grep -qiE '\.exe|java|minecraft|lichii|hookshot|navi|dolphin'; }
for p in "touche 0 209" "mots 0 581" "grappe 621 959" "plugins_fr 0 209" "suppr_fr 0 209" "stream_fr 0 239" "themes_fr 0 179" "son 0 179" "dos 0 149" "appli_fr 960 1319" "fin 1620 1919" "mots_en 0 581" "appli_en 960 1319" "plugins_en 0 209" "suppr_en 0 209" "stream_en 0 239" "themes_en 0 179"; do set -- $p
  while [ "$(ls im/$1 2>/dev/null | wc -l)" -lt $(( $3 - $2 + 1 )) ]; do
    while jeu; do sleep 20; done
    nice -n 15 blender -b --factory-startup -P film.py -- $1 $2 $3 1 72 1920 > rendu-$1.log 2>&1 & b=$!
    while kill -0 $b 2>/dev/null; do sleep 3; if jeu; then kill $b; echo "$(date +%T) pause : jeu"; fi; done; wait $b
  done; echo "$(date +%T) $1 fini"
done
for l in fr en; do nice -n 10 v/bin/python montage.py $l && echo "$(date +%T) film $l monté"; done; echo TERMINE
