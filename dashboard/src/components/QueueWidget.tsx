import React from 'react';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';

const QueueWidget: React.FC<{ data: any }> = ({ data }) => {
  // Mock timeline data for queue length
  const timelineData = [
    { time: '10:00', wait: 12 },
    { time: '11:00', wait: 45 },
    { time: '12:00', wait: 120 },
    { time: '13:00', wait: 320 }, // Peak
    { time: '14:00', wait: 180 },
    { time: '15:00', wait: 60 },
  ];

  return (
    <div>
      <div style={{ display: 'flex', gap: '2rem', marginBottom: '1.5rem' }}>
        <div>
          <div className="text-secondary" style={{ fontSize: '0.8rem' }}>Abandonment Rate</div>
          <div style={{ fontSize: '1.5rem', fontWeight: 600, color: 'var(--status-danger)' }}>
            {data.abandonment_rate}%
          </div>
        </div>
        <div>
          <div className="text-secondary" style={{ fontSize: '0.8rem' }}>Peak Wait Time</div>
          <div style={{ fontSize: '1.5rem', fontWeight: 600, color: 'var(--status-warning)' }}>
            {data.max_wait}s
          </div>
        </div>
      </div>
      
      <div style={{ height: '180px', width: '100%' }}>
        <ResponsiveContainer>
          <LineChart data={timelineData} margin={{ top: 5, right: 20, left: -20, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
            <XAxis dataKey="time" axisLine={false} tickLine={false} tick={{ fontSize: 11, fill: 'var(--text-muted)' }} />
            <YAxis axisLine={false} tickLine={false} tick={{ fontSize: 11, fill: 'var(--text-muted)' }} />
            <Tooltip 
              contentStyle={{ backgroundColor: 'var(--bg-tertiary)', border: 'none', borderRadius: '8px' }}
              itemStyle={{ color: 'var(--accent-secondary)' }}
            />
            <Line 
              type="monotone" 
              dataKey="wait" 
              stroke="var(--accent-secondary)" 
              strokeWidth={3}
              dot={{ fill: 'var(--bg-primary)', strokeWidth: 2, r: 4 }}
              activeDot={{ r: 6, fill: 'var(--accent-secondary)' }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default QueueWidget;
