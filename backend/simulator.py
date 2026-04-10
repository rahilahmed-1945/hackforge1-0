import asyncio
import time
import random
from typing import Dict, List

# Graph definition
NODES = ["A", "B", "C", "D", "E"]
# Nodes and their connections with baseline travel times
EDGES = {
    "A": {"B": 5, "C": 8},
    "B": {"C": 3, "D": 6, "A": 5},
    "C": {"A": 8, "B": 3, "E": 4},
    "D": {"B": 6, "E": 7},
    "E": {"C": 4, "D": 7}
}

class CameraNode:
    """ Distributed Processing Unit simulation. Each camera acts independently. """
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.is_online = True
        self.missed_detections = False  # Failure mode
        
    def generate_event(self, agent: dict) -> dict:
        if not self.is_online:
            return None
        if self.missed_detections and random.random() < 0.3: # Randomly drop 30% of standard detections
            return None
            
        # Emit privacy-preserving structured metadata (no demographic bias)
        return {
            "type": "detection",
            "node": self.node_id,
            "timestamp": time.time(),
            "metadata": {
                "speed_profile": agent.get("speed_profile"),
                "route_type": agent.get("route_type")
            }
        }

class Simulator:
    def __init__(self):
        self.nodes: Dict[str, CameraNode] = {nid: CameraNode(nid) for nid in NODES}
        self.agents: List[dict] = []
        self.event_queue = None
        self.running = False
        self.agent_counter = 0

    def get_system_state(self):
        return {nid: {"online": node.is_online, "failing": node.missed_detections} for nid, node in self.nodes.items()}

    def get_graph(self):
        return {"nodes": NODES, "edges": EDGES}

    def spawn_agent(self, specific_start=None):
        self.agent_counter += 1
        agent_id = f"agt_{self.agent_counter}"
        start_node = specific_start if specific_start else random.choice(NODES)
        
        next_possible = list(EDGES[start_node].keys())
        target_node = random.choice(next_possible)
        
        # Heterogeneous Data Profiles
        speed_profiles = ["fast", "normal", "slow"]
        route_types = ["commute", "delivery", "patrol"]
        
        profile = random.choice(speed_profiles)
        
        # Init agent
        agent = {
            "id": agent_id,
            "current_node": start_node,
            "target_node": target_node,
            "start_time": time.time(),
            "speed_profile": profile,
            "route_type": random.choice(route_types),
            "progress": 0.0,
            "status": "in_transit",
            "last_node": start_node,
            "paused": False,
            "delay": 0.0
        }
        self._calculate_travel_time(agent)
        self.agents.append(agent)
        
        # Initial independent detection event by camera
        self._trigger_detection(start_node, agent)

    def _calculate_travel_time(self, agent):
        base_time = EDGES[agent["current_node"]][agent["target_node"]]
        speed_factors = {"fast": 0.6, "normal": 1.0, "slow": 1.4}
        vel_variance = random.uniform(0.9, 1.1)
        agent["travel_time"] = base_time * speed_factors[agent["speed_profile"]] * vel_variance

    def _trigger_detection(self, node_id, agent):
        node = self.nodes.get(node_id)
        if node:
            event = node.generate_event(agent)
            if event:
                event["agent_id"] = agent["id"]
                self.event_queue.put_nowait(event)

    def toggle_camera(self, node_id, online: bool):
        if node_id in self.nodes:
            self.nodes[node_id].is_online = online

    def toggle_failure(self, node_id, force_fail: bool):
        if node_id in self.nodes:
            self.nodes[node_id].missed_detections = force_fail

    def pause_agent(self, agent_id: str):
        for a in self.agents:
            if a["id"] == agent_id:
                a["paused"] = True
                
    def resume_agent(self, agent_id: str):
        for a in self.agents:
            if a["id"] == agent_id:
                a["paused"] = False

    async def run_loop(self):
        print("Backend: Simulator physics loop started.")
        self.running = True
        
        try:
            # Start with 4 agents
            for _ in range(4):
                self.spawn_agent()
                
            while self.running:
                current_time = time.time()
                
                # Step physics/positions
                for agent in self.agents:
                    if agent["status"] == "in_transit":
                        if agent.get("paused", False):
                            agent["delay"] += 0.5
                            continue
                            
                        elapsed = current_time - agent["start_time"] - agent.get("delay", 0.0)
                        agent["progress"] = max(0.0, min(1.0, elapsed / agent["travel_time"]))
                        
                        if agent["progress"] >= 1.0:
                            agent["status"] = "arrived"
                            agent["last_node"] = agent["current_node"]
                            agent["current_node"] = agent["target_node"]
                            agent["delay"] = 0.0 # reset for next leg
                            
                            self._trigger_detection(agent["current_node"], agent)
                            
                            # Decide next
                            next_possible = list(EDGES[agent["current_node"]].keys())
                            if len(next_possible) > 1 and agent["last_node"] in next_possible:
                                # Prefer not to bounce back immediately 
                                next_possible.remove(agent["last_node"])
                                
                            agent["target_node"] = random.choice(next_possible)
                            agent["start_time"] = current_time
                            self._calculate_travel_time(agent)
                            agent["status"] = "in_transit"
                            agent["progress"] = 0.0
                
                # Continuous system state propagation stream
                state_event = {
                    "type": "system_state",
                    "timestamp": current_time,
                    "agents": [{
                        "id": a["id"], 
                        "from": a["current_node"], 
                        "to": a["target_node"], 
                        "progress": a["progress"],
                        "paused": a.get("paused", False),
                        "delay": a.get("delay", 0.0)
                    } for a in self.agents],
                    "nodes": self.get_system_state()
                }
                self.event_queue.put_nowait(state_event)
                
                await asyncio.sleep(0.5) # 2 Hz update rate
        except Exception as e:
            print(f"Simulator CRITICAL error: {e}")
            import traceback
            traceback.print_exc()
