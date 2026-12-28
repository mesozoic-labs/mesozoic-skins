#!/bin/bash
# live.sh: compare the live website's files for both animals with those on the website's main branch, then open the pages.
cd /home/user/website || exit 1
git fetch -q origin main
for f in static/img/animals/stegosaurus_stenops-anatomical.webp static/img/animals/stegosaurus_stenops-detail.webp static/img/animals/keuppia_levante-robot.webp static/img/animals/keuppia_levante-detail.webp static/models/stegosaurus_stenops-anatomical.glb static/models/keuppia_levante-robot.glb static/videos/stegosaurus_stenops_anatomical_reference_walk.mp4 static/videos/turntables/stegosaurus_stenops-anatomical.mp4 static/videos/turntables/keuppia_levante-robot.mp4; do
  want=$(git show FETCH_HEAD:$f | sha256sum | cut -c1-16)
  have=$(curl -s -L -A "site-check/1.0" --max-time 30 "https://mesozoiclabs.com/${f#static/}?check=$RANDOM" | sha256sum | cut -c1-16)
  [ "$want" = "$have" ] && echo "same       ${f#static/}" || echo "DIFFERENT  ${f#static/}"
done
for p in /animals/stegosaurus /animals/keuppia_levante /docs/fossil-record/stegosaurus_stenops /docs/fossil-record/keuppia_levante /docs/aquatic-models /play; do
  curl -s -L -A "site-check/1.0" -o /dev/null -w "%{http_code} $p\n" --max-time 30 "https://mesozoiclabs.com$p"
done
