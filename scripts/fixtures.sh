#!/bin/sh
set -eu
out=${1:-fixtures}
mkdir -p "$out"
# Generated color and silence only: no customer media or third-party recordings.
ffmpeg -nostdin -hide_banner -loglevel error \
  -f lavfi -i "color=c=blue:s=1920x1080:r=30" \
  -f lavfi -i "anullsrc=r=48000:cl=stereo" \
  -t 1 -c:v libx264 -pix_fmt yuv420p -c:a aac "$out/fictional.mp4"
ffmpeg -nostdin -hide_banner -loglevel error -n -f lavfi -i "color=c=red:s=1920x1080:r=30" \
  -t 1 -c:v libx264 -pix_fmt yuv420p "$out/mismatch-no-audio.mp4"
