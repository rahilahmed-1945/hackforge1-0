import React from 'react';
import { Settings, PauseCircle, PlayCircle } from 'lucide-react';
import { getColorForAgent } from './NetworkGraph';

const BASE_URL = "http://127.0.0.1:8000"; // ✅ FIXED

export default function SimulationControls({ nodesState, agents }) {

  const toggleNode = async (nodeId, currentlyOnline) => {
    try {
      await fetch(`${BASE_URL}/api/node/${nodeId}/toggle`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ online: !currentlyOnline })
      });
    } catch (e) {
      console.error("❌ toggleNode error:", e);
    }
  };

  const forceFail = async (nodeId, currentFailState) => {
    try {
      await fetch(`${BASE_URL}/api/node/${nodeId}/fail`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ force_fail: !currentFailState })
      });
    } catch (e) {
      console.error("❌ forceFail error:", e);
    }
  };

  const togglePauseAgent = async (agentId, isPaused) => {
    try {
      const endpoint = isPaused ? 'resume' : 'pause';
      await fetch(`${BASE_URL}/api/agent/${agentId}/${endpoint}`, {
        method: 'POST'
      });
    } catch (e) {
      console.error("❌ togglePauseAgent error:", e);
    }
  };

  return (
    <div className="panel" style={{ padding: '0.8rem', display: 'flex', flexDirection: 'column', gap: '0.8rem', maxHeight: '350px', overflowY: 'auto' }}>

      {/* Agents */}
      <div>
        <h2 style={{ fontSize: '0.9rem', marginBottom: '0.5rem', color: 'var(--accent)' }}>
          Agent Interventions
        </h2>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '6px' }}>
          {agents.map(a => (
            <div key={a.id} style={{ display: 'flex', justifyContent: 'space-between', padding: '6px', background: 'rgba(255,255,255,0.05)', borderRadius: '4px' }}>

              <span style={{ color: getColorForAgent(a.id), fontWeight: 'bold' }}>
                {a.id}
              </span>

              <button
                onClick={() => togglePauseAgent(a.id, a.paused)}
                style={{ background: 'none', border: 'none', cursor: 'pointer' }}
              >
                {a.paused ? <PlayCircle size={16} /> : <PauseCircle size={16} />}
              </button>

            </div>
          ))}
        </div>
      </div>

      <hr style={{ borderColor: 'rgba(255,255,255,0.1)' }} />

      {/* Nodes */}
      <div>
        <h2 style={{ fontSize: '0.9rem', marginBottom: '0.5rem', color: 'var(--text-dim)' }}>
          Node Interventions
        </h2>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
          {Object.entries(nodesState).map(([nid, state]) => (
            <div key={nid} style={{ display: 'flex', justifyContent: 'space-between', padding: '6px', background: 'rgba(255,255,255,0.05)', borderRadius: '4px' }}>

              <span style={{ fontWeight: 'bold' }}>Node {nid}</span>

              <div style={{ display: 'flex', gap: '1rem' }}>

                <button
                  onClick={() => forceFail(nid, state.failing)}
                >
                  {state.failing ? 'Failing...' : 'Force Miss'}
                </button>

                <input
                  type="checkbox"
                  checked={state.online}
                  onChange={() => toggleNode(nid, state.online)}
                />

              </div>

            </div>
          ))}
        </div>
      </div>

    </div>
  );
}