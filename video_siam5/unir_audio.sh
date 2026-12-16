#!/usr/bin/env bash
# Une su voz grabada con el video.  Uso:  ./unir_audio.sh mi_voz.m4a
# Acepta mp3, m4a, wav, ogg (notas de voz del celular sirven).
set -e
VOZ="${1:?Indique el archivo de audio, ej: ./unir_audio.sh mi_voz.m4a}"
ffmpeg -y -i siam5_promo_sin_audio.mp4 -i "$VOZ" \
  -af "highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11,apad" \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest \
  siam5_promo_final.mp4
echo "Listo: siam5_promo_final.mp4"
