import React, { useState, useEffect, useRef } from 'react';
import NetworkGraph from './components/NetworkGraph';
import IntelligencePanel from './components/IntelligencePanel';
import SystemProperties from './components/SystemProperties';
import SimulationControls from './components/SimulationControls';
import './index.css';

export default function App() {
  const [graphData, setGraphData] = useState(null);
  const [agents, setAgents] = useState([]);
  const [nodesState, setNodesState] = useState({});
  const [predictions, setPredictions] = useState({});
  const [decisions, setDecisions] = useState({});
  const [explanations, setExplanations] = useState({});

  const wsRef = useRef(null); // ✅ prevents double connection bug

  useEffect(() => {
    if (wsRef.current) return; // ✅ avoid duplicate socket

    const socket = new WebSocket('ws://127.0.0.1:8000/ws');
    wsRef.current = socket;

    // ✅ CONNECTED
    socket.onopen = () => {
      console.log("✅ WebSocket connected");
    };

    // ❌ ERROR
    socket.onerror = (err) => {
      console.error("❌ WebSocket error:", err);
    };

    // 🔌 CLOSED
    socket.onclose = () => {
      console.log("🔌 WebSocket closed");
    };

    // 📡 DATA RECEIVED
    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);

        console.log("📦 WS DATA:", data); // 🔥 DEBUG
        console.log("📊 Predictions count:", Object.keys(data.predictions || {}).length);

        if (data.type === 'init_graph') {
          setGraphData(data.graph);
        }
        else if (data.type === 'unified_state') {
          setAgents(data.agents || []);
          setNodesState(data.nodes || {});
          setPredictions(data.predictions || {});
          setDecisions(data.decisions || {});
          setExplanations(data.explanations || {});
        }

      } catch (e) {
        console.error("❌ JSON parse error:", e);
      }
    };

  }, []);

  return (
    <div className="dashboard-layout">

      {/* GRAPH */}
      <div className="graph-container">
        {graphData ? (
          <NetworkGraph
            graph={graphData}
            agents={agents}
            nodesState={nodesState}
          />
        ) : (
          <div style={{ color: 'white', padding: '2rem' }}>
            Connecting to Server...
          </div>
        )}
      </div>

      {/* RIGHT PANEL */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', height: '100%', overflowY: 'hidden' }}>

        <SystemProperties />

        <SimulationControls
          nodesState={nodesState}
          agents={agents}
        />

        <IntelligencePanel
          agents={agents}
          predictions={predictions}
          decisions={decisions}
          explanations={explanations}
        />

      </div>
    </div>
  );
}