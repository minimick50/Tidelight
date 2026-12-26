#!/bin/bash
# live.sh : is what people download from GitHub the build in PLAY, byte for byte, and how big is it?
. "$(dirname "$0")/env.sh"; D=$S/live; rm -rf "${D:?}"; mkdir -p $D; cd $D; curl -sSfL -o t.zip https://github.com/minimick50/Tidelight/archive/refs/heads/main.zip && unzip -q t.zip 'Tidelight-main/PLAY/*'
for f in $(ls $R/PLAY); do cmp -s Tidelight-main/PLAY/$f $R/PLAY/$f && echo "same  $f" || echo "DIFFERENT  $f"; done; [ -x Tidelight-main/PLAY/Tidelight.x86_64 ] || echo "THE LINUX PROGRAM MAY NOT BE RUN (chmod +x is lost)"; echo "the zip: $(($(stat -c %s t.zip)/1000000)) MB"; rm -rf "${D:?}"
