#!/bin/bash
cd ~/fr
while pgrep -x appear >/dev/null; do sleep 5; done   # wait for the 1e10-pair S run
xargs -P 4 -I{} sh -c '{}' < jobs.txt
echo done > res/QUEUE_DONE
