#!/bin/bash
# ใช้: ./make_clip.sh C01 <เริ่มพากย์ในไฟล์เสียง> <ยาว> <หน่วงก่อนพากย์>
set -e
cd "$(dirname "$0")"
C=$1; SS=$2; DUR=$3; DELAY=$4
rm -rf build/$C && python3 anim.py $C >/dev/null && node render_frames.js build/$C
ffmpeg -v error -y -framerate 30 -i build/$C/f%04d.png -ss $SS -t $DUR -i ../../assets/voice.wav \
  -filter_complex "[1:a]adelay=${DELAY}|${DELAY},apad[a]" -map 0:v -map "[a]" -shortest \
  -c:v libx264 -crf 19 -pix_fmt yuv420p -c:a aac -b:a 160k ../$C-code-test.mp4
echo done $C
