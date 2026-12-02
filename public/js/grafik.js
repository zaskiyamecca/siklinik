// Grafik batang mendatar satu seri, dengan nilai di ujung batang.
function grafikBatang(id, data, satuan) {
  const kanvas = document.getElementById(id);
  if (!kanvas || typeof Chart === 'undefined') return;
  const format = (n) => satuan === 'rupiah'
    ? 'Rp' + Math.round(n).toLocaleString('id-ID')
    : String(n);

  const labelNilai = {
    id: 'labelNilai',
    afterDatasetsDraw(chart) {
      const { ctx } = chart;
      ctx.save();
      ctx.fillStyle = '#374151';
      ctx.font = '12px system-ui, sans-serif';
      ctx.textBaseline = 'middle';
      chart.getDatasetMeta(0).data.forEach((batang, i) => {
        ctx.fillText(format(data.nilai[i]), batang.x + 6, batang.y);
      });
      ctx.restore();
    },
  };

  new Chart(kanvas, {
    type: 'bar',
    data: {
      labels: data.label,
      datasets: [{ data: data.nilai, backgroundColor: '#be123c', borderRadius: 4, maxBarThickness: 22 }],
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      animation: false,
      layout: { padding: { right: satuan === 'rupiah' ? 80 : 28 } },
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: (c) => `${format(c.raw)}${satuan === 'rupiah' ? '' : ' ' + satuan}` } },
      },
      scales: {
        x: { beginAtZero: true, display: false },
        y: { grid: { display: false }, border: { color: '#d1d5db' } },
      },
    },
    plugins: [labelNilai],
  });
}
