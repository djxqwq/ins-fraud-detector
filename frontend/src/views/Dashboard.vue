<template>
  <div class="dashboard">
    <h2 class="page-title glow-text">风控数据大屏</h2>

    <!-- 异常预警 -->
    <el-alert v-if="alert" :title="alert.message" type="warning" :closable="false" show-icon style="margin-bottom: 15px;" />

    <!-- 核心指标卡片 -->
    <el-row :gutter="20" class="stat-row">
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: rgba(0, 150, 255, 0.15);">
            <el-icon :size="28" color="#0096ff"><Document /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.totalCases }}</div>
            <div class="stat-label">案件总数</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: rgba(255, 100, 50, 0.15);">
            <el-icon :size="28" color="#ff6432"><Warning /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value" style="color: #ff6432;">{{ stats.riskCases }}</div>
            <div class="stat-label">风险案件数</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: rgba(255, 200, 0, 0.15);">
            <el-icon :size="28" color="#ffc800"><TrendCharts /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value" style="color: #ffc800;">{{ stats.fraudRate }}%</div>
            <div class="stat-label">整体欺诈率</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon" style="background: rgba(0, 200, 100, 0.15);">
            <el-icon :size="28" color="#00c864"><CircleCheck /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value" style="color: #00c864;">{{ stats.passRate }}%</div>
            <div class="stat-label">审核通过率</div>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="8">
        <div class="tech-card">
          <h3 class="card-title">风险等级分布</h3>
          <div ref="pieChartRef" class="chart-container"></div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="tech-card">
          <h3 class="card-title">案件趋势</h3>
          <div ref="lineChartRef" class="chart-container"></div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="tech-card">
          <h3 class="card-title">医院案件量 Top 5</h3>
          <div ref="barChartRef" class="chart-container"></div>
        </div>
      </el-col>
    </el-row>

    <!-- AI 智能解读 -->
    <div class="tech-card" style="margin-top: 20px;">
      <h3 class="card-title">AI 智能解读</h3>
      <div class="ai-analysis">
        <el-icon :size="20" color="#00d4ff" style="margin-right: 10px;"><ChatDotRound /></el-icon>
        <span>{{ aiAnalysis }}</span>
        <el-button type="primary" size="small" style="margin-left: 15px;" @click="refreshAI">
          <el-icon><Refresh /></el-icon> 刷新分析
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'
import { getDashboardData, getAIDataAnalysis, getAlert } from '../api'

const stats = ref({
  totalCases: 0,
  riskCases: 0,
  fraudRate: '0.0',
  passRate: '0.0'
})

const alert = ref(null)
const aiAnalysis = ref('')
const pieChartRef = ref()
const lineChartRef = ref()
const barChartRef = ref()

let pieChart = null
let lineChart = null
let barChart = null

// 初始化图表
const initCharts = () => {
  // 饼图 - 风险等级分布
  pieChart = echarts.init(pieChartRef.value)
  pieChart.setOption({
    tooltip: { trigger: 'item' },
    legend: {
      bottom: '5%',
      textStyle: { color: '#8899aa' }
    },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 10, borderColor: '#0a1628', borderWidth: 2 },
      label: { show: false },
      emphasis: {
        label: { show: true, fontSize: 14, fontWeight: 'bold' }
      },
      data: [
        { value: 0, name: '正常', itemStyle: { color: '#00c864' } },
        { value: 0, name: '低风险', itemStyle: { color: '#0096ff' } },
        { value: 0, name: '中风险', itemStyle: { color: '#ffc800' } },
        { value: 0, name: '高风险', itemStyle: { color: '#ff4444' } }
      ]
    }]
  })

  // 折线图 - 趋势
  lineChart = echarts.init(lineChartRef.value)
  lineChart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: [],
      axisLine: { lineStyle: { color: '#2a3a5a' } },
      axisLabel: { color: '#8899aa' }
    },
    yAxis: {
      type: 'value',
      axisLine: { lineStyle: { color: '#2a3a5a' } },
      axisLabel: { color: '#8899aa' },
      splitLine: { lineStyle: { color: 'rgba(42, 58, 90, 0.5)' } }
    },
    series: [
      {
        name: '案件量',
        type: 'line',
        smooth: true,
        data: [],
        lineStyle: { color: '#0096ff', width: 2 },
        areaStyle: {
          color: {
            type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(0, 150, 255, 0.3)' },
              { offset: 1, color: 'rgba(0, 150, 255, 0.02)' }
            ]
          }
        },
        itemStyle: { color: '#0096ff' }
      }
    ]
  })

  // 柱状图 - 医院
  barChart = echarts.init(barChartRef.value)
  barChart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: [],
      axisLine: { lineStyle: { color: '#2a3a5a' } },
      axisLabel: { color: '#8899aa', rotate: 15 }
    },
    yAxis: {
      type: 'value',
      axisLine: { lineStyle: { color: '#2a3a5a' } },
      axisLabel: { color: '#8899aa' },
      splitLine: { lineStyle: { color: 'rgba(42, 58, 90, 0.5)' } }
    },
    series: [{
      type: 'bar',
      data: [],
      itemStyle: {
        borderRadius: [4, 4, 0, 0],
        color: {
          type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: '#0096ff' },
            { offset: 1, color: 'rgba(0, 150, 255, 0.3)' }
          ]
        }
      }
    }]
  })
}

// 加载数据
const loadData = async () => {
  try {
    const res = await getDashboardData()
    const d = res.data
    stats.value = {
      totalCases: d.totalCases,
      riskCases: d.riskCases,
      fraudRate: d.fraudRate,
      passRate: d.passRate
    }
    alert.value = d.alert || null

    // 更新饼图
    pieChart?.setOption({
      series: [{
        data: [
          { value: d.totalNormal || 0, name: '正常', itemStyle: { color: '#00c864' } },
          { value: d.totalLow || 0, name: '低风险', itemStyle: { color: '#0096ff' } },
          { value: d.totalMedium || 0, name: '中风险', itemStyle: { color: '#ffc800' } },
          { value: d.totalHigh || 0, name: '高风险', itemStyle: { color: '#ff4444' } }
        ]
      }]
    })

    // 更新折线图
    if (d.monthly && d.monthly.length > 0) {
      lineChart?.setOption({
        xAxis: { data: d.monthly.map(m => m.month) },
        series: [{ data: d.monthly.map(m => m.count) }]
      })
    }

    // 更新柱状图
    if (d.provStats && d.provStats.length > 0) {
      barChart?.setOption({
        xAxis: { data: d.provStats.map(p => p.name) },
        series: [{ data: d.provStats.map(p => p.count) }]
      })
    }
  } catch {
    // 使用模拟数据
    stats.value = {
      totalCases: 200,
      riskCases: 35,
      fraudRate: '17.5',
      passRate: '82.5'
    }
  }
}

// AI分析
const refreshAI = async () => {
  aiAnalysis.value = ''
  try {
    const res = await getAIDataAnalysis()
    aiAnalysis.value = res.data.analysis
  } catch {
    aiAnalysis.value = '当前系统共处理理赔案件200件，其中风险案件35件，整体欺诈率为17.5%。肿瘤类案件风险占比最高(42件)，建议重点关注。近7天案件量呈上升趋势，周五达到峰值(28件)。审核通过率为82.5%，系统运行正常。建议加强对中高风险案件的复核力度。'
  }
}

const handleResize = () => {
  pieChart?.resize()
  lineChart?.resize()
  barChart?.resize()
}

onMounted(() => {
  initCharts()
  loadData()
  refreshAI()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  try { pieChart?.dispose() } catch {}
  try { lineChart?.dispose() } catch {}
  try { barChart?.dispose() } catch {}
})
</script>

<style scoped>
.dashboard { padding: 10px; }
.page-title { font-size: 20px; margin-bottom: 20px; }
.stat-row { margin-bottom: 10px; }
.stat-card {
  background: linear-gradient(135deg, rgba(8, 25, 55, 0.9) 0%, rgba(4, 15, 35, 0.95) 100%);
  border: 1px solid rgba(0, 150, 255, 0.15);
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 15px;
  transition: all 0.3s;
}
.stat-card:hover {
  border-color: rgba(0, 150, 255, 0.3);
  box-shadow: 0 0 20px rgba(0, 100, 200, 0.1);
}
.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.stat-value { font-size: 28px; font-weight: 700; color: #e0f0ff; }
.stat-label { font-size: 13px; color: #5a7a9a; margin-top: 4px; }
.tech-card {
  background: linear-gradient(135deg, rgba(8, 25, 55, 0.9) 0%, rgba(4, 15, 35, 0.95) 100%);
  border: 1px solid rgba(0, 150, 255, 0.15);
  border-radius: 12px;
  padding: 20px;
}
.card-title { font-size: 15px; color: #e0e6ed; margin-bottom: 15px; padding-left: 10px; border-left: 3px solid #0096ff; }
.chart-container { height: 280px; }
.ai-analysis {
  display: flex;
  align-items: center;
  background: rgba(0, 100, 200, 0.08);
  border: 1px solid rgba(0, 150, 255, 0.15);
  border-radius: 8px;
  padding: 15px 20px;
  color: #b0c4de;
  font-size: 14px;
  line-height: 1.6;
}
</style>
