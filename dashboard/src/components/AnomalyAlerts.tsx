import React from 'react';
import { AlertCircle, AlertTriangle, ShieldAlert } from 'lucide-react';

const AnomalyAlerts: React.FC<{ count: number }> = ({ count }) => {
  const anomalies = [
    { type: 'DEAD_ZONE', severity: 'high', message: 'Zone "Mens Grooming" has 0 visits today', time: '10m ago' },
    { type: 'QUEUE_SPIKE', severity: 'medium', message: 'Billing wait time exceeded 5 mins', time: '1h ago' },
  ];

  if (count === 0) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>
        <ShieldAlert size={48} style={{ margin: '0 auto 1rem', opacity: 0.2 }} />
        <p>No operational anomalies detected.</p>
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      {anomalies.map((anomaly, i) => (
        <div key={i} style={{
          padding: '1rem',
          borderRadius: '8px',
          background: anomaly.severity === 'high' ? 'rgba(214, 48, 49, 0.1)' : 'rgba(253, 203, 110, 0.1)',
          borderLeft: `4px solid ${anomaly.severity === 'high' ? 'var(--status-danger)' : 'var(--status-warning)'}`,
          display: 'flex',
          gap: '1rem',
          alignItems: 'flex-start'
        }}>
          <div style={{ marginTop: '2px' }}>
            {anomaly.severity === 'high' ? 
              <AlertCircle size={18} color="var(--status-danger)" /> : 
              <AlertTriangle size={18} color="var(--status-warning)" />
            }
          </div>
          <div style={{ flex: 1 }}>
            <div style={{ fontWeight: 600, fontSize: '0.9rem', marginBottom: '0.25rem', color: 'var(--text-primary)' }}>
              {anomaly.type.replace('_', ' ')}
            </div>
            <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
              {anomaly.message}
            </div>
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
            {anomaly.time}
          </div>
        </div>
      ))}
    </div>
  );
};

export default AnomalyAlerts;
