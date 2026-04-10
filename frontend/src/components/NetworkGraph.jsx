import React, { useMemo } from 'react';

// Hardcoded positions for aesthetic layout
const NODE_POSITIONS = {
  "A": { x: 150, y: 150 },
  "B": { x: 400, y: 100 },
  "C": { x: 250, y: 350 },
  "D": { x: 600, y: 250 },
  "E": { x: 450, y: 450 }
};

const AGENT_COLORS = ['#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899', '#06b6d4', '#14b8a6'];
export const getColorForAgent = (id) => {
  const num = parseInt(id.toString().replace(/\D/g, ''), 10) || 0;
  return AGENT_COLORS[num % AGENT_COLORS.length];
};

export default function NetworkGraph({ graph, agents, nodesState }) {
  
  const edges = useMemo(() => {
    const list = [];
    const seen = new Set();
    Object.keys(graph.edges).forEach(source => {
      Object.keys(graph.edges[source]).forEach(target => {
        const id1 = `${source}-${target}`;
        const id2 = `${target}-${source}`;
        if (!seen.has(id1) && !seen.has(id2)) {
          seen.add(id1);
          list.push({ source, target });
        }
      });
    });
    return list;
  }, [graph]);

  return (
    <svg width="100%" height="100%" style={{ position: 'absolute', top: 0, left: 0 }}>
      {/* Draw edges */}
      {edges.map(e => {
        const p1 = NODE_POSITIONS[e.source];
        const p2 = NODE_POSITIONS[e.target];
        if (!p1 || !p2) return null;
        return (
          <line 
            key={`${e.source}-${e.target}`}
            x1={p1.x} y1={p1.y} x2={p2.x} y2={p2.y}
            stroke="rgba(255,255,255,0.1)" strokeWidth="4"
          />
        );
      })}

      {/* Draw active agents */}
      {agents.map(agent => {
        const p1 = NODE_POSITIONS[agent.from];
        const p2 = NODE_POSITIONS[agent.to];
        if (!p1 || !p2) return null;
        const x = p1.x + (p2.x - p1.x) * agent.progress;
        const y = p1.y + (p2.y - p1.y) * agent.progress;
        
        return (
          <circle 
            key={agent.id}
            cx={x} cy={y} r="8"
            fill={getColorForAgent(agent.id)}
            style={{ filter: `drop-shadow(0 0 6px ${getColorForAgent(agent.id)}80)` }}
          />
        );
      })}

      {/* Draw nodes */}
      {graph.nodes.map(n => {
        const p = NODE_POSITIONS[n];
        if (!p) return null;
        const state = nodesState[n] || {};
        const isOnline = state.online !== false;
        const color = isOnline ? "var(--bg)" : "var(--offline)";
        const strokeColor = isOnline ? "var(--text)" : "var(--offline)";

        return (
          <g key={n} transform={`translate(${p.x}, ${p.y})`} className="node">
            <circle 
              r="20" fill={color} stroke={strokeColor} strokeWidth="3"
            />
            <text x="0" y="5" textAnchor="middle" fontSize="14">
              {n}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
