#!/usr/bin/env bash
# Mở RARS với đúng bài, đúng thư mục (để RARS tìm thấy in20.txt...).
# Dùng: ./run.sh 4 | ./run.sh 17 | ./run.sh hoc
cd "$(dirname "$(readlink -f "$0")")" || exit 1
JAR="$PWD/rars/rars1_6.jar"
case "$1" in
    4)   cd s04 && exec java -jar "$JAR" g g09_s04.asm ;;
    17)  cd s17 && exec java -jar "$JAR" g g09_s17.asm ;;
    hoc) exec xdg-open mau/hoc.html ;;
    *)   echo "Dùng: ./run.sh 4 | ./run.sh 17 | ./run.sh hoc"; exit 1 ;;
esac
