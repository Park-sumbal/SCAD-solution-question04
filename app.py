"""CampusEats spike: /status (polling) vs /stream (SSE) for 50 simulated orders."""
import asyncio, json, random, time
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import StreamingResponse

N = 50
orders = {i: {"status": "received", "changed_at": time.time()} for i in range(N)}
subs = {i: [] for i in range(N)}

async def simulate(i):                       # received -> cooking -> ready -> (new order) ...
    await asyncio.sleep(random.uniform(0, 5))
    while True:
        for s in ["cooking", "ready", "received"]:
            await asyncio.sleep(random.uniform(4, 8))
            orders[i] = {"status": s, "changed_at": time.time()}
            for q in subs[i]:
                q.put_nowait(orders[i])

@asynccontextmanager
async def lifespan(app):
    tasks = [asyncio.create_task(simulate(i)) for i in range(N)]
    yield
    for t in tasks: t.cancel()

app = FastAPI(lifespan=lifespan)

@app.get("/status/{oid}")                    # variant A: client polls every 2 s
async def status(oid: int):
    return orders[oid]

@app.get("/stream/{oid}")                    # variant B: server pushes on change
async def stream(oid: int):
    async def gen():
        q = asyncio.Queue(); subs[oid].append(q)
        try:
            yield f"data: {json.dumps(orders[oid])}\n\n"
            while True:
                yield f"data: {json.dumps(await q.get())}\n\n"
        finally:
            subs[oid].remove(q)
    return StreamingResponse(gen(), media_type="text/event-stream")
