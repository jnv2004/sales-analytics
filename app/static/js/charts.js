/**
 * Shared Chart Defaults
 * Consistent dark-theme Chart.js configuration.
 */

const ChartDefaults = {
  colors: {
    primary: '#6366f1',
    secondary: '#06b6d4',
    green: '#22c55e',
    amber: '#f59e0b',
    red: '#ef4444',
    purple: '#8b5cf6',
    palette: ['#6366f1','#06b6d4','#22c55e','#f59e0b','#8b5cf6','#ef4444','#f97316','#14b8a6','#84cc16','#ec4899'],
  },

  baseOptions() {
    return {
      responsive: true,
      maintainAspectRatio: false,
      animation: { duration: 600, easing: 'easeInOutQuart' },
      plugins: {
        legend: {
          labels: {
            color: '#94a3b8',
            font: { family: 'DM Sans', size: 12 },
            boxWidth: 12,
            padding: 16,
          }
        },
        tooltip: {
          backgroundColor: '#1a2235',
          borderColor: 'rgba(255,255,255,0.1)',
          borderWidth: 1,
          titleColor: '#f1f5f9',
          bodyColor: '#94a3b8',
          padding: 12,
          cornerRadius: 8,
          titleFont: { family: 'Syne', size: 13 },
          bodyFont: { family: 'DM Sans', size: 12 },
        }
      },
      scales: {
        x: {
          grid: { color: 'rgba(255,255,255,0.04)', drawBorder: false },
          ticks: { color: '#64748b', font: { family: 'DM Sans', size: 11 } },
          border: { color: 'transparent' },
        },
        y: {
          grid: { color: 'rgba(255,255,255,0.04)', drawBorder: false },
          ticks: {
            color: '#64748b',
            font: { family: 'DM Sans', size: 11 },
            callback: v => v != null ? '$' + (v >= 1000 ? (v / 1000).toFixed(0) + 'k' : v) : ''
          },
          border: { color: 'transparent' },
        }
      }
    };
  },

  lineOptions(yLabel = '') {
    const opts = this.baseOptions();
    return opts;
  },

  barOptions() {
    return this.baseOptions();
  },

  doughnutOptions() {
    return {
      responsive: true,
      maintainAspectRatio: false,
      animation: { duration: 600 },
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            color: '#94a3b8',
            font: { family: 'DM Sans', size: 11 },
            boxWidth: 10,
            padding: 12,
          }
        },
        tooltip: {
          backgroundColor: '#1a2235',
          borderColor: 'rgba(255,255,255,0.1)',
          borderWidth: 1,
          titleColor: '#f1f5f9',
          bodyColor: '#94a3b8',
          padding: 12,
          cornerRadius: 8,
        }
      },
      cutout: '65%',
    };
  }
};
