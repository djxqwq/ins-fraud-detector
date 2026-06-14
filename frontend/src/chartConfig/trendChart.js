export const trendChartConfig = {
  tooltip: { trigger: 'axis' },
  legend: { textStyle: { color: '#8899aa' }, bottom: 0 },
  grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
  xAxis: {
    type: 'category',
    data: ['1月', '2月', '3月', '4月', '5月', '6月'],
    axisLabel: { color: '#8899aa' }
  },
  yAxis: [
    { type: 'value', name: '案件量', axisLabel: { color: '#8899aa' }, splitLine: { lineStyle: { color: 'rgba(42,58,90,0.5)' } } },
    { type: 'value', name: '欺诈率(%)', axisLabel: { color: '#8899aa' }, splitLine: { show: false } }
  ],
  series: [
    { name: '案件量', type: 'bar', data: [30, 35, 28, 42, 38, 45], itemStyle: { color: '#0096ff', borderRadius: [4, 4, 0, 0] } },
    { name: '欺诈率', type: 'line', yAxisIndex: 1, data: [12, 15, 10, 18, 14, 17], lineStyle: { color: '#ff6432' }, itemStyle: { color: '#ff6432' } }
  ]
}
