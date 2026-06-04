import React, { useEffect, useRef } from 'react';

const HeatmapWidget: React.FC<{ data: any }> = ({ data }) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    if (!canvasRef.current) return;
    
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Draw store layout blueprint (mock)
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.1)';
    ctx.lineWidth = 2;
    
    // Outer walls
    ctx.strokeRect(50, 50, 700, 400);
    
    // Entrance
    ctx.fillStyle = 'rgba(255, 255, 255, 0.05)';
    ctx.fillRect(350, 450, 100, 20);
    ctx.fillStyle = 'var(--text-muted)';
    ctx.font = '12px Inter';
    ctx.fillText('ENTRANCE', 370, 485);

    // Draw some shelves/zones
    const zones = [
      { x: 100, y: 100, w: 150, h: 60, name: 'Lipsticks' },
      { x: 100, y: 250, w: 150, h: 60, name: 'Foundation' },
      { x: 350, y: 150, w: 100, h: 150, name: 'New Arrivals' },
      { x: 550, y: 100, w: 150, h: 60, name: 'Skincare' },
      { x: 550, y: 300, w: 150, h: 100, name: 'Billing' },
    ];

    zones.forEach(z => {
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.2)';
      ctx.strokeRect(z.x, z.y, z.w, z.h);
      ctx.fillStyle = 'rgba(255, 255, 255, 0.3)';
      ctx.fillText(z.name, z.x + 10, z.y + 20);
    });

    // Draw heatmap points (mocking the API data)
    // A real implementation would use simpleheat or similar library
    const drawHeatPoint = (x: number, y: number, intensity: number) => {
      const radius = 40 * intensity;
      const gradient = ctx.createRadialGradient(x, y, 0, x, y, radius);
      
      // Color scale based on intensity
      if (intensity > 0.8) {
        gradient.addColorStop(0, 'rgba(214, 48, 49, 0.8)'); // Red
        gradient.addColorStop(0.5, 'rgba(253, 203, 110, 0.5)'); // Yellow
      } else if (intensity > 0.4) {
        gradient.addColorStop(0, 'rgba(253, 203, 110, 0.7)'); // Yellow
        gradient.addColorStop(0.5, 'rgba(0, 206, 201, 0.4)'); // Teal
      } else {
        gradient.addColorStop(0, 'rgba(108, 92, 231, 0.6)'); // Purple
        gradient.addColorStop(0.5, 'rgba(108, 92, 231, 0.2)'); // Purple light
      }
      
      gradient.addColorStop(1, 'rgba(0, 0, 0, 0)');
      
      ctx.fillStyle = gradient;
      ctx.beginPath();
      ctx.arc(x, y, radius, 0, Math.PI * 2);
      ctx.fill();
    };

    // Global composition for blending heatmap colors
    ctx.globalCompositeOperation = 'screen';

    // Mock hotspots
    drawHeatPoint(400, 200, 0.9); // Center display (hot)
    drawHeatPoint(600, 350, 0.85); // Billing (hot)
    drawHeatPoint(150, 130, 0.6); // Lipsticks (warm)
    drawHeatPoint(180, 280, 0.4); // Foundation (cool)
    drawHeatPoint(600, 130, 0.5); // Skincare (warm)

    // Reset composite operation
    ctx.globalCompositeOperation = 'source-over';

  }, [data]);

  return (
    <div style={{ width: '100%', overflowX: 'auto', background: 'rgba(0,0,0,0.2)', borderRadius: '8px' }}>
      <canvas 
        ref={canvasRef} 
        width={800} 
        height={500} 
        style={{ display: 'block', margin: '0 auto', maxWidth: '100%', height: 'auto' }}
      />
    </div>
  );
};

export default HeatmapWidget;
