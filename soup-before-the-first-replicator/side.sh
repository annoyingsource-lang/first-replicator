#!/bin/bash
# P1: soup size and mutation; P2: knockouts; P4: takeover in four backgrounds
cd "$(dirname "$0")"; mkdir -p side
./soup 201 12 4000 240 - side/n12_a.bin > side/n12_a.log
./soup 202 12 4000 240 - side/n12_b.bin > side/n12_b.log
./soup 203 14 4000 0 - side/mut0_a.bin > side/mut0_a.log
./soup 204 14 4000 0 - side/mut0_b.bin > side/mut0_b.log
./soup 205 14 4000 240 - side/ko_comma_a.bin 0 0 44 > side/ko_comma_a.log
./soup 206 14 4000 240 - side/ko_comma_b.bin 0 0 44 > side/ko_comma_b.log
./soup 207 14 4000 240 - side/ko_lt_a.bin 0 0 60 > side/ko_lt_a.log
./soup 208 14 4000 240 - side/ko_lt_b.bin 0 0 60 > side/ko_lt_b.log
for bg in U S H P; do python3 fix.py $bg 12 200 128 side/fix.txt > /dev/null; done
./soup 209 16 4000 240 - side/n16_a.bin > side/n16_a.log
echo done > side/DONE
