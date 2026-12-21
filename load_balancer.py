from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from typing import List
import asyncio
import time

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import Response
import httpx

try:
    import psutil
except ImportError:
    psutil = None


@dataclass
class Node:
    name: str
    url: str
    status: str = "healthy"
    latency: float = 0.0
    connections: int = 0
    requests_total: int = 0          
    cpu: float = 0.0                  
    simulated_failure: bool = False  


nodes: List[Node] = [
    Node("node1", "http://localhost:8001"),
    Node("node2", "http://localhost:8002"),
    Node("node3", "http://localhost:8003"),
]
current_strategy = "round_robin"
rr_index = 0


async def health_check():
    async with httpx.AsyncClient(timeout=2) as client:
        while True:
            for n in nodes:
                #  
                if n.simulated_failure:
                    n.status = "unhealthy"
                    n.latency = 0.0
                    continue
                try:
                    start = time.time()
                    r = await client.get(f"{n.url}/health")
                    if r.status_code == 200:
                        n.status = "healthy"
                        n.latency = (time.time() - start) * 1000
                        # 
                        if psutil:
                            n.cpu = psutil.cpu_percent(interval=None)
                    else:
                        n.status = "unhealthy"
                except Exception:
                    n.status = "unhealthy"
                    n.latency = 0.0
            await asyncio.sleep(5)


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(health_check())
    try:
        yield
    finally:
        task.cancel()


app = FastAPI(title="Smart Load Balancer", lifespan=lifespan)


@app.get("/lb/status")
def status():
    return {
        "strategy": current_strategy,
        "nodes": [
            {
                "name": n.name,
                "status": n.status,
                "latency": round(n.latency, 2),
                "conns": n.connections,
                "requests": n.requests_total,   
                "cpu": round(n.cpu, 2),          
                "simulated_failure": n.simulated_failure,
            }
            for n in nodes
        ],
    }


@app.post("/lb/strategy/{name}")
def set_strategy(name: str):
    global current_strategy
    if name not in ("round_robin", "least_connections", "adaptive"):
        raise HTTPException(400, f"Stratégie inconnue : {name}")
    current_strategy = name
    return {"strategy": name}


@app.post("/lb/simulate-failure/{name}")
def fail(name: str):
    for n in nodes:
        if n.name == name:
            n.simulated_failure = True     
            n.status = "unhealthy"
            n.latency = 0.0
            return {"status": "failed", "node": name}
    raise HTTPException(404, f"Node {name} inconnu")


@app.post("/lb/recover/{name}")
def recover(name: str):
    for n in nodes:
        if n.name == name:
            n.simulated_failure = False     
            n.status = "healthy"
            return {"status": "recovered", "node": name}
    raise HTTPException(404, f"Node {name} inconnu")


def _pick_node():
    global rr_index
    healthy = [n for n in nodes if n.status == "healthy" and not n.simulated_failure]
    if not healthy:
        raise HTTPException(503, "No healthy nodes available")

    if current_strategy == "round_robin":
        node = healthy[rr_index % len(healthy)]
        rr_index += 1
    elif current_strategy == "least_connections":
        node = min(healthy, key=lambda n: n.connections)
    elif current_strategy == "adaptive":
        node = min(healthy, key=lambda n: n.latency + (n.connections * 10))
    else:
        node = healthy[0]
    return node


@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy(path: str, request: Request):
    excluded = {"host", "content-length", "connection", "transfer-encoding"}
    forward_headers = {
        k: v for k, v in request.headers.items() if k.lower() not in excluded
    }
    body = await request.body()

    attempts = 0
    last_error = None
    while attempts < 2:
        node = _pick_node()
        node.connections += 1
        node.requests_total += 1           
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                start = time.time()
                resp = await client.request(
                    request.method,
                    f"{node.url}/{path}",
                    content=body,
                    headers=forward_headers,
                )
                
                elapsed = (time.time() - start) * 1000
                node.latency = (node.latency * 0.7) + (elapsed * 0.3)
            return Response(
                content=resp.content,
                status_code=resp.status_code,
                headers={"X-Node": node.name, "X-Strategy": current_strategy},
            )
        except (httpx.ConnectError, httpx.TimeoutException) as e:
            node.status = "unhealthy"
            last_error = e
            attempts += 1
            continue
        finally:
            node.connections = max(0, node.connections - 1)

    raise HTTPException(503, f"All nodes failed: {last_error}")