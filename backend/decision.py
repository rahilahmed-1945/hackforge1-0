import time
from typing import Dict, Any

class DecisionModule:
    """ Reinforcement Learning (RL) framed Decision system acting as an MDP. """
    
    def __init__(self):
        # Heuristic Q-Table mapping state signatures to actions based on expected reward
        # State formulation: (delay_severity, missed_detection)
        # delay_severity: 0 (on time), 1 (late), 2 (very late)
        # missed_detection: True/False
        # Action: WAIT or ALERT
        
        self.q_table = {
            (0, False): {"WAIT": 10.0, "ALERT": -5.0},   # Normal behavior
            (1, False): {"WAIT": 5.0,  "ALERT": -2.0},   # Slightly late, better wait
            (2, False): {"WAIT": -2.0, "ALERT": 8.0},    # Very late, probable incident
            (0, True):  {"WAIT": 0.0,  "ALERT": 5.0},    # Missed detection at node
            (1, True):  {"WAIT": -5.0, "ALERT": 10.0},   # Late and missed detection
            (2, True):  {"WAIT": -10.0,"ALERT": 15.0},   # Critical incident
        }

    def _get_delay_state(self, delay_sec: float) -> int:
        if delay_sec < 5.0:
            return 0
        elif delay_sec < 10.0:
            return 1
        return 2

    def decide(self, current_time: float, expected_eta: float, is_missed_detection: bool, node_online: bool) -> Dict[str, Any]:
        start_time = time.perf_counter()
        
        # State observation
        # expected vs actual
        delay = max(0.0, current_time - expected_eta) if expected_eta else 0.0
        delay_state = self._get_delay_state(delay)
        
        # Adjust state if target node is known to be offline (camera failure)
        # If offline, the delay is expected, so it might not be a real incident.
        eff_miss = is_missed_detection and node_online 
        
        state_key = (delay_state, eff_miss)
        
        # Action selection (Greedy over Q-Table)
        q_vals = self.q_table.get(state_key, {"WAIT": 0.0, "ALERT": 0.0})
        action = "ALERT" if q_vals["ALERT"] > q_vals["WAIT"] else "WAIT"
        
        # Reward logic metadata (for XAI framing)
        reward_rationale = f"Maximized Q-Value: {max(q_vals.values())} (Minimize false alerts & missed detections in state space)"
        
        latency_ms = (time.perf_counter() - start_time) * 1000
        
        return {
            "action": action,
            "state_observed": {
                "delay_sec": round(delay, 2),
                "is_missed": is_missed_detection,
                "node_status": "Online" if node_online else "Offline"
            },
            "reward_rationale": reward_rationale,
            "latency_ms": round(latency_ms, 3)
        }
