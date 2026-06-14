export const hospitalChartConfig = {
  tooltip: { trigger: 'axis' },
  grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
  xAxis: { type: 'category', data: ['市一医院', '中心医院', '省人民医院', '协和医院', '社区医院'], axisLabel: { color: '#8899aa', rotate: 15 } },
  yAxis: { type: 'value', axisLabel: { color: '#8899aa' }, splitLine: { lineStyle: { color: 'rgba(42,58,90,0.5)' } } },
  series: [{
    type: 'bar',
    data: [45, 38, 52, 30, 18],
    itemStyle: {
      borderRadius: [4, 4, 0, 0],
      color: {
        type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
        colorStops: [
          { offset: 0, color: '#0096ff' },
          { offset: 1, color: 'rgba(0,150,255,0.3)' }
        ]
      }
    }
  }]
}
