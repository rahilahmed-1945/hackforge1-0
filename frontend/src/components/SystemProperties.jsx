import React from 'react';
import { Shield, EyeOff, Cpu, Clock } from 'lucide-react';

export default function SystemProperties() {
  return (
    <div className="panel" style={{ padding: '1rem' }}>
      <h2 style={{ fontSize: '0.95rem', marginBottom: '0.8rem', border: 'none' }}>
        System Constraints & Verification
      </h2>
      <div className="prop-grid">
        <div className="prop-item">
          <EyeOff size={16} color="var(--wait)"/>
          <div>
            <div style={{ fontWeight: 600 }}>Privacy-Preserved</div>
            <div style={{ fontSize: '10px', color: 'var(--text-dim)' }}>No live video / No PII</div>
          </div>
        </div>
        <div className="prop-item">
          <Shield size={16} color="var(--accent)"/>
          <div>
            <div style={{ fontWeight: 600 }}>Bias-Aware</div>
            <div style={{ fontSize: '10px', color: 'var(--text-dim)' }}>No demographic logic</div>
          </div>
        </div>
        <div className="prop-item">
          <Cpu size={16} color="var(--text)"/>
          <div>
            <div style={{ fontWeight: 600 }}>Decentralized</div>
            <div style={{ fontSize: '10px', color: 'var(--text-dim)' }}>Independent Nodes</div>
          </div>
        </div>
        <div className="prop-item">
          <Clock size={16} color="var(--alert)"/>
          <div>
            <div style={{ fontWeight: 600 }}>RL/MDP Framed</div>
            <div style={{ fontSize: '10px', color: 'var(--text-dim)' }}>Adaptive logic</div>
          </div>
        </div>
      </div>
    </div>
  );
}
