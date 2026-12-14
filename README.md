# SCD Assignment 3: load-test spikes (Q3 LibSeat, Q4 CampusEats)

Tool used to generate the code: Claude Sonnet 5.5. Tested with Python 3, FastAPI 0.168, Uvicorn 0.56, Locust 2.48.

## Setup
    pip install fastapi uvicorn locust

## Q3: LibSeat booking (in-request vs queued)
    cd q3
    ./run_all.sh StudentV1 100 v1_100     # /v1/bookings, 100 users
    ./run_all.sh StudentV1 200 v1_200
    ./run_all.sh StudentV2 100 v2_100     # /v2/bookings, 100 users
    ./run_all.sh StudentV2 200 v2_200
Each run starts the server, runs Locust headless for 45 s (spawn rate 20/s, wait_time 1-3 s), saves CSV/HTML in `results/`, and writes the queue depth to `results/<tag>.queue.json`.
Interactive UI instead: `uvicorn app:app --port 8000` then `locust -f locustfile.py StudentV1 --host http://localhost:8000` and open http://localhost:8089.

## Q4: CampusEats status (polling vs SSE)
    cd q4
    ./run_all.sh PollUser 50 poll_50      # also 100 and 200
    ./run_all.sh SSEUser 50 sse_50        # also 100 and 200
50 s per run, spawn rate 25/s. Staleness is reported as custom Locust rows (`poll-staleness`, `sse-staleness`) in the stats CSV.

Note: server and Locust ran on one CPU core, so absolute numbers are indicative only.
