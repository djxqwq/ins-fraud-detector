export const ageChartConfig = {
  tooltip: { trigger: 'axis' },
  legend: { textStyle: { color: '#8899aa' }, bottom: 0 },
  grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
  xAxis: { type: 'category', data: ['18-30', '31-40', '41-50', '51-60', '60+'], axisLabel: { color: '#8899aa' } },
  yAxis: { type: 'value', axisLabel: { color: '#8899aa' }, splitLine: { lineStyle: { color: 'rgba(42,58,90,0.5)' } } },
  series: [
    { name: '正常', type: 'bar', stack: 'total', data: [25, 30, 20, 15, 8], itemStyle: { color: '#00c864' } },
    { name: '风险', type: 'bar', stack: 'total', data: [3, 5, 10, 15, 12], itemStyle: { color: '#ff4444' } }
  ]
}
