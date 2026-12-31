#!/usr/bin/env bash
# Cài Java bản đầy đủ (RARS cần Java có cửa sổ). Chạy 1 lần: ./setup.sh
set -e
sudo apt update
sudo apt install -y default-jre
java -version 2>&1 | head -1
echo "Xong. Chạy: ./run.sh 4   hoặc   ./run.sh 17"
