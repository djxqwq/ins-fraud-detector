export const statusChartConfig = {
  tooltip: { trigger: 'item' },
  legend: { textStyle: { color: '#8899aa' }, bottom: 0 },
  series: [{
    type: 'pie',
    radius: ['35%', '65%'],
    data: [
      { value: 80, name: '已归档', itemStyle: { color: '#00c864' } },
      { value: 35, name: '复核中', itemStyle: { color: '#ffc800' } },
      { value: 15, name: '已预测', itemStyle: { color: '#0096ff' } },
      { value: 5, name: '待预测', itemStyle: { color: '#8899aa' } }
    ],
    itemStyle: { borderRadius: 6, borderColor: '#0a1628', borderWidth: 2 }
  }]
}
