#!/usr/bin/env bash
# Render every scene at 1080p30 and stitch them into neural_radar_fields.mp4.
# Needs: manim (Community, >=0.18), LaTeX + dvisvgm, ffmpeg.
set -euo pipefail
cd "$(dirname "$0")"
SCENES="S01Title S02Array S03Pipeline S04Ghost S05NeuralField S06Uncertainty S07Results S08Takeaways"
MEDIA=${MEDIA:-media}
for s in $SCENES; do
  manim -r 1920,1080 --fps 30 --media_dir "$MEDIA" neural_radar_fields.py "$s" &
done
wait
: > list.txt
for s in $SCENES; do echo "file '$MEDIA/videos/neural_radar_fields/1080p30/$s.mp4'" >> list.txt; done
ffmpeg -y -f concat -safe 0 -i list.txt -c:v libx264 -crf 23 -preset slow -pix_fmt yuv420p \
  -movflags +faststart neural_radar_fields.mp4
rm list.txt
echo "Wrote neural_radar_fields.mp4"
