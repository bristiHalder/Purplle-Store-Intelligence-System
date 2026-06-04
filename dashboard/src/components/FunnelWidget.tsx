import React from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';

const FunnelWidget: React.FC<{ data: any[] }> = ({ data }) => {
  if (!data || data.length === 0) return <div>No data available</div>;

  return (
    <div style={{ height: '250px', width: '100%' }}>
      <ResponsiveContainer>
        <BarChart
          data={data}
          layout="vertical"
          margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
        >
          <XAxis type="number" hide />
          <YAxis 
            dataKey="stage" 
            type="category" 
            axisLine={false} 
            tickLine={false} 
            tick={{ fill: 'var(--text-secondary)', fontSize: 12 }} 
            width={90}
          />
          <Tooltip 
            cursor={{ fill: 'rgba(255,255,255,0.05)' }}
            contentStyle={{ 
              backgroundColor: 'var(--bg-tertiary)', 
              borderColor: 'var(--border-light)',
              borderRadius: '8px',
              color: 'var(--text-primary)'
            }}
            formatter={(value: any, name: any, props: any) => [
              `${value} (${props.payload.percentage}%)`, 'Count'
            ]}
          />
          <Bar dataKey="count" radius={[0, 4, 4, 0]} barSize={24}>
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={`rgba(108, 92, 231, ${1 - index * 0.2})`} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

export default FunnelWidget;
