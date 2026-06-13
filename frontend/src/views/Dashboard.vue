<template>
  <div class="dashboard">
    <h2 class="page-title glow-text">风控数据大屏</h2>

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
      <el-col :span="12">
        <div class="tech-card">
          <h3 class="card-title">案件风险等级分布</h3>
          <div ref="pieChartRef" class="chart-container"></div>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="tech-card">
          <h3 class="card-title">近7天案件量趋势</h3>
          <div ref="lineChartRef" class="chart-container"></div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <div class="tech-card">
          <h3 class="card-title">不同病种风险占比</h3>
          <div ref="barChartRef" class="chart-container"></div>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="tech-card">
          <h3 class="card-title">AI 智能解读</h3>
          <div class="ai-analysis">
            <div class="ai-message" v-if="aiAnalysis">
              <p>{{ aiAnalysis }}</p>
            </div>
            <div v-else class="ai-loading">
              <el-icon class="is-loading"><Loading /></el-icon>
              <span>AI 正在分析数据...</span>
            </div>
            <el-button type="primary" size="small" style="margin-top: 15px;" @click="refreshAI">
              <el-icon><Refresh /></el-icon> 刷新分析
            </el-button>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'
import { getDashboardData, getAIDataAnalysis } from '../api'

const stats = ref({
  totalCases: 0,
  riskCases: 0,
  fraudRate: '0.0',
  passRate: '0.0'
})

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
        { value: 120, name: '正常', itemStyle: { color: '#00c864' } },
        { value: 45, name: '低风险', itemStyle: { color: '#0096ff' } },
        { value: 25, name: '中风险', itemStyle: { color: '#ffc800' } },
        { value: 10, name: '高风险', itemStyle: { color: '#ff4444' } }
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
      data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日'],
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
        data: [15, 22, 18, 28, 25, 12, 20],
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
      },
      {
        name: '风险案件',
        type: 'line',
        smooth: true,
        data: [3, 5, 4, 7, 6, 2, 4],
        lineStyle: { color: '#ff6432', width: 2 },
        itemStyle: { color: '#ff6432' }
      }
    ]
  })

  // 柱状图 - 病种风险
  barChart = echarts.init(barChartRef.value)
  barChart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: ['心脏病', '糖尿病', '骨折', '肺炎', '肿瘤', '脑卒中'],
      axisLine: { lineStyle: { color: '#2a3a5a' } },
      axisLabel: { color: '#8899aa' }
    },
    yAxis: {
      type: 'value',
      axisLine: { lineStyle: { color: '#2a3a5a' } },
      axisLabel: { color: '#8899aa' },
      splitLine: { lineStyle: { color: 'rgba(42, 58, 90, 0.5)' } }
    },
    series: [{
      type: 'bar',
      data: [35, 28, 15, 22, 42, 30],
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
    stats.value = res.data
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
  loadData()
  initCharts()
  refreshAI()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  pieChart?.dispose()
  lineChart?.dispose()
  barChart?.dispose()
})
</script>

<style scoped>
.dashboard {
  padding: 10px;
}

.page-title {
  font-size: 20px;
  margin-bottom: 20px;
}

.stat-row {
  margin-bottom: 0;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 15px;
  background: linear-gradient(135deg, rgba(10, 30, 60, 0.9) 0%, rgba(5, 15, 40, 0.95) 100%);
  border: 1px solid rgba(0, 150, 255, 0.2);
  border-radius: 8px;
  padding: 20px;
  transition: all 0.3s;
}

.stat-card:hover {
  border-color: rgba(0, 150, 255, 0.5);
  box-shadow: 0 0 20px rgba(0, 150, 255, 0.15);
  transform: translateY(-2px);
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #00d4ff;
  text-shadow: 0 0 10px rgba(0, 212, 255, 0.3);
}

.stat-label {
  font-size: 13px;
  color: #8899aa;
  margin-top: 4px;
}

.card-title {
  font-size: 15px;
  color: #e0e6ed;
  margin-bottom: 15px;
  padding-left: 10px;
  border-left: 3px solid #0096ff;
}

.chart-container {
  height: 280px;
}

.ai-analysis {
  padding: 10px;
}

.ai-message {
  background: rgba(0, 100, 200, 0.1);
  border: 1px solid rgba(0, 150, 255, 0.2);
  border-radius: 8px;
  padding: 15px;
  line-height: 1.8;
  color: #b0c4de;
  font-size: 14px;
}

.ai-loading {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #0096ff;
  padding: 20px;
}
</style>
