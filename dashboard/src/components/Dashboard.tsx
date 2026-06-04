import React, { useState, useEffect } from 'react';
import { Users, ShoppingBag, Clock, AlertTriangle, Activity, Map, ArrowRight } from 'lucide-react';
import StatCard from './StatCard';
import HeatmapWidget from './HeatmapWidget';
import FunnelWidget from './FunnelWidget';
import QueueWidget from './QueueWidget';
import AnomalyAlerts from './AnomalyAlerts';

// Mock data as fallback
const mockData = {
  footfall: { total_entries: 1245, current_occupancy: 42, visitor_count: 1200, hourly_breakdown: [] },
  conversion: { rate: 24.5, funnel: [
    { stage: "Entry", count: 1200, percentage: 100 },
    { stage: "Browsed", count: 850, percentage: 70.8 },
    { stage: "Queue", count: 320, percentage: 26.6 },
    { stage: "Purchase", count: 294, percentage: 24.5 }
  ]},
  queue: { avg_wait: 45, max_wait: 320, abandonment_rate: 4.2 },
  anomaly_count: 2,
  revenue: { total: 45890, transactions: 294, avg_basket: 156 }
};

const Dashboard: React.FC = () => {
  const [data, setData] = useState<any>(mockData);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Attempt to connect to backend API
    const fetchData = async () => {
      try {
        const response = await fetch('http://localhost:8000/api/v1/analytics/dashboard');
        if (response.ok) {
          const result = await response.json();
          setData(result);
        }
      } catch (err) {
        console.warn("Backend not running, using mock data");
      } finally {
        setLoading(false);
      }
    };
    
    fetchData();
    const interval = setInterval(fetchData, 5000); // Poll every 5s
    
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="container">
      {/* Header */}
      <header className="flex justify-between items-center" style={{ marginBottom: '2rem' }}>
        <div>
          <h1 style={{ fontSize: '2rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Activity className="text-gradient" size={32} />
            <span className="text-gradient">Purplle Store Intelligence</span>
          </h1>
          <p className="text-secondary">Real-time CCTV Analytics & Operations (Store ST1076)</p>
        </div>
        <div className="glass-panel" style={{ padding: '0.5rem 1rem', display: 'flex', alignItems: 'center', gap: '1rem', borderRadius: '30px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <div style={{ width: 10, height: 10, borderRadius: '50%', background: 'var(--status-success)', boxShadow: '0 0 10px var(--status-success)' }} className="animate-pulse-slow"></div>
            <span style={{ fontSize: '0.9rem', fontWeight: 500 }}>Live System Active</span>
          </div>
        </div>
      </header>

      {/* KPI Stats Row */}
      <div className="grid-dashboard" style={{ marginBottom: '1.5rem' }}>
        <div className="col-span-3">
          <StatCard 
            title="Total Footfall" 
            value={data.footfall.total_entries.toLocaleString()} 
            icon={<Users size={24} color="var(--accent-primary)" />} 
            trend="+12% vs yesterday" 
          />
        </div>
        <div className="col-span-3">
          <StatCard 
            title="Conversion Rate" 
            value={`${data.conversion.rate.toFixed(1)}%`} 
            icon={<ShoppingBag size={24} color="var(--status-success)" />} 
            trend="+2.1% vs yesterday" 
          />
        </div>
        <div className="col-span-3">
          <StatCard 
            title="Avg Queue Wait" 
            value={`${data.queue.avg_wait.toFixed(0)}s`} 
            icon={<Clock size={24} color="var(--status-warning)" />} 
            trend="-15s vs yesterday" 
          />
        </div>
        <div className="col-span-3">
          <StatCard 
            title="Active Anomalies" 
            value={data.anomaly_count.toString()} 
            icon={<AlertTriangle size={24} color={data.anomaly_count > 0 ? "var(--status-danger)" : "var(--status-success)"} />} 
            trend="Needs attention" 
          />
        </div>
      </div>

      {/* Main Content Grid */}
      <div className="grid-dashboard">
        <div className="col-span-8 flex-col gap-6">
          <div className="glass-panel" style={{ marginBottom: '1.5rem' }}>
            <div className="flex justify-between items-center" style={{ marginBottom: '1.5rem' }}>
              <h3 style={{ fontSize: '1.2rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <Map size={20} className="text-secondary" /> Spatial Zone Heatmap
              </h3>
            </div>
            <HeatmapWidget data={data.heatmap} />
          </div>
          
          <div className="grid-dashboard" style={{ marginTop: '1.5rem' }}>
             <div className="col-span-6 glass-panel">
               <h3 style={{ fontSize: '1.2rem', marginBottom: '1.5rem' }}>Conversion Funnel</h3>
               <FunnelWidget data={data.conversion.funnel} />
             </div>
             <div className="col-span-6 glass-panel">
               <h3 style={{ fontSize: '1.2rem', marginBottom: '1.5rem' }}>Queue Operations</h3>
               <QueueWidget data={data.queue} />
             </div>
          </div>
        </div>

        <div className="col-span-4 flex-col gap-6">
          <div className="glass-panel" style={{ marginBottom: '1.5rem' }}>
            <h3 style={{ fontSize: '1.2rem', marginBottom: '1rem', color: 'var(--status-danger)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <AlertTriangle size={20} /> Operational Anomalies
            </h3>
            <AnomalyAlerts count={data.anomaly_count} />
          </div>
          
          <div className="glass-panel" style={{ flex: 1 }}>
            <h3 style={{ fontSize: '1.2rem', marginBottom: '1rem' }}>Live Event Stream</h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', height: '350px', overflowY: 'auto', paddingRight: '0.5rem' }}>
               {/* Mock event stream */}
               {[
                 { time: 'Just now', type: 'Queue Joined', detail: 'Track #102 at Billing', color: 'var(--status-info)' },
                 { time: '2m ago', type: 'Zone Entered', detail: 'Track #103 at Lipstick Aisle', color: 'var(--accent-primary)' },
                 { time: '4m ago', type: 'Purchase Completed', detail: 'Order #42 ($156)', color: 'var(--status-success)' },
                 { time: '8m ago', type: 'Store Entry', detail: 'Track #104 detected (F, 25-34)', color: 'var(--text-secondary)' },
               ].map((event, i) => (
                 <div key={i} style={{ display: 'flex', gap: '1rem', paddingBottom: '1rem', borderBottom: '1px solid var(--border-light)' }}>
                   <div style={{ minWidth: '60px', fontSize: '0.8rem', color: 'var(--text-muted)' }}>{event.time}</div>
                   <div>
                     <div style={{ fontSize: '0.9rem', fontWeight: 500, color: event.color }}>{event.type}</div>
                     <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>{event.detail}</div>
                   </div>
                 </div>
               ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
