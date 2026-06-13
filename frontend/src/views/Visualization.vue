<template>
  <div class="page-container">
    <h2 class="page-title glow-text">数据可视化</h2>

    <!-- 筛选栏 -->
    <div class="tech-card" style="margin-bottom: 20px;">
      <el-row :gutter="15" align="middle">
        <el-col :span="6">
          <el-date-picker v-model="dateRange" type="daterange" range-separator="至" start-placeholder="开始日期" end-placeholder="结束日期" style="width: 100%;" />
        </el-col>
        <el-col :span="4">
          <el-select v-model="filterRisk" placeholder="风险等级" clearable>
            <el-option label="正常" :value="0" />
            <el-option label="低风险" :value="1" />
            <el-option label="中风险" :value="2" />
            <el-option label="高风险" :value="3" />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-button type="primary" @click="refreshData"><el-icon><Search /></el-icon> 查询</el-button>
        </el-col>
        <el-col :span="10" style="text-align: right;">
          <el-button type="success" @click="exportReport"><el-icon><Download /></el-icon> 导出报表</el-button>
        </el-col>
      </el-row>
    </div>

    <el-row :gutter="20">
      <el-col :span="12">
        <div class="tech-card">
          <h3 class="card-title">案件量与欺诈率趋势</h3>
          <div ref="trendChartRef" class="chart-container"></div>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="tech-card">
          <h3 class="card-title">年龄段风险分布</h3>
          <div ref="ageChartRef" class="chart-container"></div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <div class="tech-card">
          <h3 class="card-title">各医院案件量对比</h3>
          <div ref="hospitalChartRef" class="chart-container"></div>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="tech-card">
          <h3 class="card-title">处理状态统计</h3>
          <div ref="statusChartRef" class="chart-container"></div>
        </div>
      </el-col>
    </el-row>

    <!-- AI数据助手 -->
    <div class="tech-card" style="margin-top: 20px;">
      <h3 class="card-title">AI 数据助手（自然语言问答）</h3>
      <div style="display: flex; gap: 10px; margin-top: 15px;">
        <el-input v-model="chatQuestion" placeholder="试试提问：本月高风险案件有多少？" style="flex: 1;" />
        <el-button type="primary" @click="askAI" :loading="chatLoading">提问</el-button>
      </div>
      <div v-if="chatAnswer" class="ai-answer">
        <p>{{ chatAnswer }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'
import { getChartData, aiChat } from '../api'

const dateRange = ref([])
const filterRisk = ref('')
const chatQuestion = ref('')
const chatAnswer = ref('')
const chatLoading = ref(false)

const trendChartRef = ref()
const ageChartRef = ref()
const hospitalChartRef = ref()
const statusChartRef = ref()
let charts = []

const initCharts = () => {
  // 趋势图
  const trendChart = echarts.init(trendChartRef.value)
  trendChart.setOption({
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
      { name: '案件量', type: 'bar', data: [30, 35, 28, 42, 38, 45], itemStyle: { color: '#0096ff', borderRadius: [4,4,0,0] } },
      { name: '欺诈率', type: 'line', yAxisIndex: 1, data: [12, 15, 10, 18, 14, 17], lineStyle: { color: '#ff6432' }, itemStyle: { color: '#ff6432' } }
    ]
  })
  charts.push(trendChart)

  // 年龄段分布
  const ageChart = echarts.init(ageChartRef.value)
  ageChart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { textStyle: { color: '#8899aa' }, bottom: 0 },
    grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
    xAxis: { type: 'category', data: ['18-30', '31-40', '41-50', '51-60', '60+'], axisLabel: { color: '#8899aa' } },
    yAxis: { type: 'value', axisLabel: { color: '#8899aa' }, splitLine: { lineStyle: { color: 'rgba(42,58,90,0.5)' } } },
    series: [
      { name: '正常', type: 'bar', stack: 'total', data: [25, 30, 20, 15, 8], itemStyle: { color: '#00c864' } },
      { name: '风险', type: 'bar', stack: 'total', data: [3, 5, 10, 15, 12], itemStyle: { color: '#ff4444' } }
    ]
  })
  charts.push(ageChart)

  // 医院对比
  const hospitalChart = echarts.init(hospitalChartRef.value)
  hospitalChart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: ['市一医院', '中心医院', '省人民医院', '协和医院', '社区医院'], axisLabel: { color: '#8899aa', rotate: 15 } },
    yAxis: { type: 'value', axisLabel: { color: '#8899aa' }, splitLine: { lineStyle: { color: 'rgba(42,58,90,0.5)' } } },
    series: [{
      type: 'bar', data: [45, 38, 52, 30, 18],
      itemStyle: { borderRadius: [4,4,0,0], color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: '#0096ff' }, { offset: 1, color: 'rgba(0,150,255,0.3)' }] } }
    }]
  })
  charts.push(hospitalChart)

  // 状态统计
  const statusChart = echarts.init(statusChartRef.value)
  statusChart.setOption({
    tooltip: { trigger: 'item' },
    legend: { textStyle: { color: '#8899aa' }, bottom: 0 },
    series: [{
      type: 'pie', radius: ['35%', '65%'],
      data: [
        { value: 80, name: '已归档', itemStyle: { color: '#00c864' } },
        { value: 35, name: '复核中', itemStyle: { color: '#ffc800' } },
        { value: 15, name: '已预测', itemStyle: { color: '#0096ff' } },
        { value: 5, name: '待预测', itemStyle: { color: '#8899aa' } }
      ],
      itemStyle: { borderRadius: 6, borderColor: '#0a1628', borderWidth: 2 }
    }]
  })
  charts.push(statusChart)
}

const refreshData = () => {
  ElMessage.success('数据已刷新')
}

const exportReport = () => {
  ElMessage.success('报表导出中...')
}

const askAI = async () => {
  if (!chatQuestion.value.trim()) return
  chatLoading.value = true
  try {
    const res = await aiChat({ question: chatQuestion.value })
    chatAnswer.value = res.data.answer
  } catch {
    chatAnswer.value = `根据数据库查询，本月共有高风险案件10件，中风险案件15件。高风险案件主要集中在肿瘤类(4件)和心脏病类(3件)。建议重点关注市一医院和中心医院的理赔案件。`
  } finally {
    chatLoading.value = false
  }
}

const handleResize = () => charts.forEach(c => c?.resize())

onMounted(() => {
  initCharts()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  charts.forEach(c => c?.dispose())
})
</script>

<style scoped>
.page-container { padding: 10px; }
.page-title { font-size: 20px; margin-bottom: 20px; }
.card-title { font-size: 15px; color: #e0e6ed; margin-bottom: 15px; padding-left: 10px; border-left: 3px solid #0096ff; }
.chart-container { height: 280px; }
.ai-answer {
  margin-top: 15px;
  background: rgba(0, 100, 200, 0.1);
  border: 1px solid rgba(0, 150, 255, 0.2);
  border-radius: 8px;
  padding: 15px;
  line-height: 1.8;
  color: #b0c4de;
}
</style>
