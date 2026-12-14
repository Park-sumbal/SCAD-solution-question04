#!/bin/bash
CLS=$1; USERS=$2; TAG=$3
mkdir -p results
uvicorn app:app --port 8001 --log-level warning & SRV=$!; sleep 2
locust -f locustfile.py $CLS --headless --host http://localhost:8001 -u $USERS -r 25 -t 50s \
  --csv results/$TAG --html results/$TAG.html --only-summary >/dev/null 2>&1
kill $SRV; wait $SRV 2>/dev/null
