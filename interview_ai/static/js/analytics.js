document.addEventListener('DOMContentLoaded', () => {
  const dataNode = document.getElementById('score-data');
  const canvas = document.getElementById('scoreChart');
  if (!dataNode || !canvas || typeof Chart === 'undefined') return;

  const data = JSON.parse(dataNode.textContent);
  new Chart(canvas, {
    type: 'line',
    data: {
      labels: data.labels,
      datasets: [{
        label: 'Overall score',
        data: data.scores,
        borderColor: '#4f46e5',
        backgroundColor: 'rgba(79,70,229,.10)',
        fill: true,
        tension: .35,
        pointRadius: 4,
        pointBackgroundColor: '#4f46e5'
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: { min: 0, max: 100, ticks: { stepSize: 20 }, grid: { color: '#edf0f5' } },
        x: { grid: { display: false } }
      },
      plugins: { legend: { display: false } }
    }
  });
});
