import json, random, time
from locust import HttpUser, task, constant, events

def staleness(user, name, changed_at):       # how old was the change when the phone saw it?
    events.request.fire(request_type="STALE", name=name, response_time=(time.time() - changed_at) * 1000,
                        response_length=0, exception=None, context={})

class PollUser(HttpUser):
    wait_time = constant(2)                  # phone polls every 2 s
    def on_start(self):
        self.oid, self.last = random.randint(0, 49), None
    @task
    def poll(self):
        d = self.client.get(f"/status/{self.oid}", name="/status").json()
        if self.last is not None and d["status"] != self.last:
            staleness(self, "poll-staleness", d["changed_at"])
        self.last = d["status"]

class SSEUser(HttpUser):
    wait_time = constant(1)
    @task
    def watch(self):
        oid, first = random.randint(0, 49), True
        with self.client.get(f"/stream/{oid}", stream=True, name="/stream", catch_response=True) as r:
            for line in r.iter_lines():
                if line.startswith(b"data:"):
                    d = json.loads(line[5:])
                    if not first:
                        staleness(self, "sse-staleness", d["changed_at"])
                    first = False
            r.success()
