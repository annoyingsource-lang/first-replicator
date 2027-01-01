#!/bin/bash
# stage 1+2 on pairs of real aged programs: 4 x 2.5e9 pairs
cd "$(dirname "$0")"; mkdir -p cand
for k in 1 2 3 4; do ./appear $((7000+k)) 2500000000 S pool_all.bin cand/S_$k.txt > cand/S_$k.log & done; wait
