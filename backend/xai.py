import time
from typing import Dict, Any

class XAIModule:
    """ Explainable AI module providing human-readable reasoning for RL decisions. """
    
    def generate_explanation(self, decision_data: dict, prediction_data: dict, agent_id: str) -> Dict[str, Any]:
        start_time = time.perf_counter()
        
        action = decision_data.get("action", "WAIT")
        obs = decision_data.get("state_observed", {})
        delay = obs.get("delay_sec", 0.0)
        missed = obs.get("is_missed", False)
        node_status = obs.get("node_status", "Online")
        
        # 🔥 NEW: extract alert-specific info
        target = prediction_data.get("predicted_next", "Unknown")
        alert_node = prediction_data.get("alert_node", target)
        agent = prediction_data.get("agent_id", agent_id)

        # 🧠 Construct explanation
        reasoning = f"(Agent {agent}) "

        if action == "ALERT":
            reasoning += f"🚨 ALERT: Agent {agent} did NOT arrive at node {alert_node} within expected time. "

            if node_status == "Offline":
                reasoning += "However, the node is currently offline, so detection failure may be due to system issues. "
            else:
                reasoning += "This indicates a potential anomaly such as route deviation, delay, or missed detection. "

            reasoning += "Decision triggered based on time-threshold violation and MDP reward optimization."

        else:
            if node_status == "Offline":
                reasoning += f"WAIT: Node {target} is offline. Delay is expected due to system condition."
            elif delay > 0.0:
                reasoning += f"WAIT: Minor delay ({delay}s) observed towards node {target}. Within acceptable limits."
            else:
                reasoning += f"WAIT: Agent movement is normal towards node {target}."

        latency_ms = (time.perf_counter() - start_time) * 1000
        
        return {
            "explanation": reasoning,
            "latency_ms": round(latency_ms, 3)
        }