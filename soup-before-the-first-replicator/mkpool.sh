#!/bin/bash
# 32 independent soups of 2^14 programs, aged 6000 epochs at the paper's mutation rate (0.024%)
cd "$(dirname "$0")"; mkdir -p pool logs
seq 101 132 | xargs -P 4 -I{} sh -c './soup {} 14 6000 240 - pool/a{}.bin > logs/a{}.log'
