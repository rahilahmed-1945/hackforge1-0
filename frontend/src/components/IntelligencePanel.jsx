import React from 'react';
import { Activity, ShieldAlert, CheckCircle } from 'lucide-react';
import { getColorForAgent } from './NetworkGraph';

export default function IntelligencePanel({ agents, predictions, decisions, explanations }) {

  const getEtaCountdown = (etaTime) => {
    if (!etaTime) return 'N/A';
    const now = Date.now() / 1000;
    const diff = etaTime - now;
    if (diff < 0) return `Late by ${Math.abs(diff).toFixed(1)}s`;
    return `${diff.toFixed(1)}s`;
  };

  return (
    <div className="panel" style={{ flex: 1, overflowY: 'auto' }}>

      <h2 style={{ fontSize: '0.95rem', display: 'flex', alignItems: 'center', gap: '6px' }}>
        <Activity size={16} color="var(--accent)" />
        Live Agent Intelligence
      </h2>

      <div className="events-container">

        {agents.map((agent) => {
          const pred = predictions[agent.id];
          const dec = decisions[agent.id];
          const xai = explanations[agent.id];

          const action = dec?.action || "WAIT";
          const isAlert = action === "ALERT";

          return (
            <div
              key={agent.id}
              className={`event-item ${isAlert ? 'alert-card' : ''}`}
              style={{
                border: isAlert ? "1px solid red" : "none",
                background: isAlert ? "rgba(255,0,0,0.15)" : "rgba(255,255,255,0.05)",
                borderRadius: "6px",
                padding: "8px",
                marginBottom: "6px"
              }}
            >

              {/* HEADER */}
              <div className="event-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>

                <span style={{ display: 'flex', gap: '8px', alignItems: 'center', color: getColorForAgent(agent.id) }}>
                  {isAlert
                    ? <ShieldAlert size={16} color="red" />
                    : <CheckCircle size={16} color="lime" />}
                  Agent {agent.id}
                </span>

                <span style={{
                  padding: "2px 6px",
                  borderRadius: "4px",
                  fontSize: "10px",
                  background: isAlert ? "red" : "green",
                  color: "white",
                  fontWeight: "bold"
                }}>
                  {action}
                </span>

              </div>

              {/* DETAILS */}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', marginTop: '6px', fontSize: '11px' }}>

                {/* Prediction */}
                <div style={{ background: 'rgba(255,255,255,0.05)', padding: '6px', borderRadius: '4px' }}>
                  <strong style={{ color: 'var(--text-dim)' }}>Prediction Logic</strong><br />

                  Target: {
                    Array.isArray(pred?.predicted_next)
                      ? pred.predicted_next.join(", ")
                      : pred?.predicted_next || "..."
                  }<br />

                  ETA: {getEtaCountdown(pred?.eta)}<br />
                  Confidence: {pred?.confidence || 'N/A'}
                </div>

                {/* Decision */}
                <div style={{ background: 'rgba(255,255,255,0.05)', padding: '6px', borderRadius: '4px' }}>
                  <strong style={{ color: 'var(--text-dim)' }}>Decision Engine</strong><br />

                  Delay: {dec?.state_observed?.delay_sec || 0}s<br />

                  Compute: {
                    (dec?.latency_ms || 0) +
                    (pred?.latency_ms || 0) +
                    (xai?.latency_ms || 0)
                  } ms
                </div>

              </div>

              {/* EXPLANATION */}
              <div
                style={{
                  color: 'white',
                  background: isAlert ? 'rgba(255,0,0,0.2)' : 'rgba(59,130,246,0.1)',
                  padding: '8px',
                  borderRadius: '4px',
                  marginTop: '6px',
                  borderLeft: isAlert ? '3px solid red' : '3px solid var(--accent)'
                }}
              >
                {xai?.explanation || "Waiting for explanation..."}
              </div>

            </div>
          );
        })}

        {agents.length === 0 && (
          <div style={{ fontSize: '0.85rem', color: 'var(--text-dim)', textAlign: 'center' }}>
            No active agents in simulation.
          </div>
        )}

      </div>
    </div>
  );
}