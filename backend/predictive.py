import time
import random
from typing import Dict, Any
from simulator import EDGES, NODES

class PredictiveModule:
    """ Predicts next node and ETA with computational latency tracking. """
    def __init__(self):
        self.history = {}

    def predict(self, agent_id: str, current_node: str, timestamp: float, metadata: dict) -> Dict[str, Any]:
        start_time = time.perf_counter()
        
        # Heterogeneous inputs to adjust ETA
        speed_profile = metadata.get("speed_profile", "normal")
        
        # Simple history to avoid U-turns if possible
        agent_hist = self.history.get(agent_id, [])
        if len(agent_hist) == 0 or agent_hist[-1] != current_node:
            agent_hist.append(current_node)
        self.history[agent_id] = agent_hist
        
        possible_next = list(EDGES[current_node].keys())
        last_node = agent_hist[-2] if len(agent_hist) > 1 else None
        
        # Simple predictive heuristic logic (Markov-ish)
        if len(possible_next) > 1 and last_node in possible_next:
            possible_next.remove(last_node)
            
        predicted_next = possible_next[0] # Just predicting the first available non-return node
        
        base_time = EDGES[current_node][predicted_next]
        speed_factors = {"fast": 0.6, "normal": 1.0, "slow": 1.4}
        predicted_travel_time = base_time * speed_factors.get(speed_profile, 1.0)
        
        eta = timestamp + predicted_travel_time
        
        latency_ms = (time.perf_counter() - start_time) * 1000
        # Simulated confidence logic (lower travel times generally have higher conf, +/- noise)
        confidence = max(0.4, min(0.98, 1.0 - (predicted_travel_time * 0.02) + random.uniform(-0.05, 0.05)))
        return {
            "predicted_next": predicted_next,
            "eta": eta,
            "confidence": round(confidence, 2),
            "latency_ms": round(latency_ms, 3)
        }
