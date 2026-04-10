import asyncio
import json
import time
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from simulator import Simulator, EDGES
from predictive import PredictiveModule
from decision import DecisionModule
from xai import XAIModule

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sim = Simulator()
pred_mod = PredictiveModule()
dec_mod = DecisionModule()
xai_mod = XAIModule()

clients = set()

latest_predictions = {}
latest_decisions = {}
latest_explanations = {}

# 🔥 Agent-based expectation
agent_expectations = {}

ALERT_BUFFER = 8.0   # slightly higher = realistic


class NodeControl(BaseModel):
    online: bool


class FailControl(BaseModel):
    force_fail: bool


@app.get("/")
async def root():
    return {
        "status": "online",
        "service": "Urban Surveillance AI Backend",
        "endpoints": ["/ws", "/api/node", "/api/agent"],
        "simulator_running": sim.running
    }


@app.on_event("startup")
async def startup():
    print("🚀 Backend starting...")

    sim.event_queue = asyncio.Queue()

    asyncio.create_task(sim.run_loop())
    asyncio.create_task(intelligence_loop())


# ============================
# INTELLIGENCE LOOP
# ============================
async def intelligence_loop():
    print("🧠 Intelligence loop started")
    await asyncio.sleep(0.1)

    while True:
        try:
            event = await sim.event_queue.get()
            print("📡 Event:", event.get("type"))

            # ============================
            # ALERT CHECK
            # ============================
            if event["type"] == "system_state":
                current_time = time.time()

                for aid, info in agent_expectations.items():

                    print(f"⏱ {aid} waiting for {info['valid_nodes']}")

                    if info["reached"]:
                        continue

                    if current_time > info["eta"] + ALERT_BUFFER:

                        print(f"🚨 ALERT: {aid} did NOT reach any of {info['valid_nodes']}")

                        dec_data = dec_mod.decide(current_time, info["eta"], True, True)

                        xai_data = xai_mod.generate_explanation(
                            dec_data,
                            {
                                "predicted_next": ", ".join(info["valid_nodes"]),
                                "alert_node": ", ".join(info["valid_nodes"]),
                                "agent_id": aid
                            },
                            aid
                        )

                        latest_decisions[aid] = dec_data
                        latest_explanations[aid] = xai_data

                        info["reached"] = True  # stop repeat alerts

                await broadcast({
                    "type": "unified_state",
                    "timestamp": current_time,
                    "agents": event["agents"],
                    "nodes": event["nodes"],
                    "predictions": latest_predictions,
                    "decisions": latest_decisions,
                    "explanations": latest_explanations
                })

                continue

            # ============================
            # DETECTION EVENTS
            # ============================
            if event["type"] == "detection":
                agent_id = event["agent_id"]
                node = event["node"]
                timestamp = event["timestamp"]

                print(f"📍 {agent_id} detected at {node}")

                # ----------------------------------
                # STEP 1: CHECK IF PREVIOUS EXPECTATION MET
                # ----------------------------------
                if agent_id in agent_expectations:
                    prev = agent_expectations[agent_id]

                    if node in prev["valid_nodes"]:
                        print(f"✅ {agent_id} reached valid node {node}")
                        prev["reached"] = True
                    else:
                        print(f"⚠️ {agent_id} reached unexpected node {node}")

                # ----------------------------------
                # STEP 2: CALCULATE REALISTIC ETA
                # ----------------------------------
                valid_next_nodes = list(EDGES[node].keys())
                avg_time = sum(EDGES[node].values()) / len(EDGES[node])

                # ----------------------------------
                # STEP 3: CREATE NEW EXPECTATION
                # (ONLY if previous is completed OR new agent)
                # ----------------------------------
                if (
                    agent_id not in agent_expectations or
                    agent_expectations[agent_id]["reached"]
                ):
                    agent_expectations[agent_id] = {
                        "valid_nodes": valid_next_nodes,
                        "eta": timestamp + avg_time,
                        "reached": False
                    }

                    print(f"🎯 {agent_id} must reach ANY of {valid_next_nodes}")
                else:
                    print(f"⏳ {agent_id} still pending previous expectation")

                # ----------------------------------
                # UI UPDATE
                # ----------------------------------
                latest_predictions[agent_id] = {
                    "predicted_next": valid_next_nodes,
                    "eta": timestamp + avg_time,
                    "confidence": 1.0
                }

                dec_data = dec_mod.decide(timestamp, None, False, True)

                xai_data = xai_mod.generate_explanation(
                    dec_data,
                    {"predicted_next": ", ".join(valid_next_nodes)},
                    agent_id
                )

                latest_decisions[agent_id] = dec_data
                latest_explanations[agent_id] = xai_data

        except Exception as e:
            print("❌ Intelligence loop error:", e)
            import traceback
            traceback.print_exc()
            await asyncio.sleep(1)


# ============================
# BROADCAST
# ============================
async def broadcast(message: dict):
    if not clients:
        return

    msg = json.dumps(message, default=str)

    dead = set()
    for ws in clients:
        try:
            await ws.send_text(msg)
        except:
            dead.add(ws)

    for ws in dead:
        clients.remove(ws)


# ============================
# WEBSOCKET
# ============================
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    clients.add(websocket)

    await websocket.send_text(json.dumps({
        "type": "init_graph",
        "graph": sim.get_graph()
    }))

    try:
        while True:
            await websocket.receive_text()
    except:
        clients.remove(websocket)


# ============================
# API ENDPOINTS
# ============================
@app.put("/api/node/{node_id}/toggle")
async def toggle_node(node_id: str, control: NodeControl):
    sim.toggle_camera(node_id, control.online)
    return {"status": "ok"}


@app.put("/api/node/{node_id}/fail")
async def fail_node(node_id: str, control: FailControl):
    sim.toggle_failure(node_id, control.force_fail)
    return {"status": "ok"}


@app.post("/api/agent/{agent_id}/pause")
async def pause_agent(agent_id: str):
    sim.pause_agent(agent_id)
    return {"status": "ok"}


@app.post("/api/agent/{agent_id}/resume")
async def resume_agent(agent_id: str):
    sim.resume_agent(agent_id)
    return {"status": "ok"}