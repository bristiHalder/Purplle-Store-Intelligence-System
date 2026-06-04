import React from 'react';

interface StatCardProps {
  title: string;
  value: string | number;
  icon: React.ReactNode;
  trend?: string;
}

const StatCard: React.FC<StatCardProps> = ({ title, value, icon, trend }) => {
  return (
    <div className="glass-panel" style={{ height: '100%' }}>
      <div className="flex justify-between items-center" style={{ marginBottom: '1rem' }}>
        <h4 className="text-secondary" style={{ fontSize: '0.9rem', fontWeight: 500 }}>{title}</h4>
        <div style={{ 
          background: 'rgba(255,255,255,0.05)', 
          padding: '0.5rem', 
          borderRadius: '12px' 
        }}>
          {icon}
        </div>
      </div>
      
      <div style={{ fontSize: '2.5rem', fontWeight: 700, fontFamily: 'Outfit', lineHeight: 1.1 }}>
        {value}
      </div>
      
      {trend && (
        <div style={{ 
          marginTop: '1rem', 
          fontSize: '0.8rem', 
          color: trend.includes('+') || trend.includes('up') ? 'var(--status-success)' : 
                 trend.includes('-') || trend.includes('down') ? 'var(--status-warning)' : 'var(--text-muted)' 
        }}>
          {trend}
        </div>
      )}
    </div>
  );
};

export default StatCard;
