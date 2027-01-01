from fastapi import FastAPI, HTTPException
from app.consistent_hash import ConsistentHash

app = FastAPI(title="Consistent Hashing Demo")

hash_ring = ConsistentHash(virtual_nodes=100)

# Initial servers
hash_ring.add_node("server-A")
hash_ring.add_node("server-B")
hash_ring.add_node("server-C")


@app.get("/")
def home():
    return {"message": "Consistent Hashing Demo"}

@app.get("/route/{key}")
def route_request(key: str):
    node = hash_ring.get_node(key)

    if node is None:
        raise HTTPException(503, "No servers available")

    return {
        "key": key,
        "assigned_server": node
    }


@app.post("/nodes/{node}")
def add_server(node: str):
    hash_ring.add_node(node)

    return {
        "message": f"{node} added",
        "servers": sorted(hash_ring.nodes)
    }


@app.delete("/nodes/{node}")
def remove_server(node: str):
    if node not in hash_ring.nodes:
        raise HTTPException(404, "Server not found")

    hash_ring.remove_node(node)

    return {
        "message": f"{node} removed",
        "servers": sorted(hash_ring.nodes)
    }


@app.get("/nodes")
def get_servers():
    return {
        "servers": sorted(hash_ring.nodes),
        "virtual_nodes_per_server": hash_ring.virtual_nodes
    }