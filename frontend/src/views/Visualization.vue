<template>
  <div class="page-container">
    <h2 class="page-title glow-text">数据可视化</h2>

    <!-- 筛选栏 -->
    <div class="tech-card" style="margin-bottom: 20px;">
      <el-row :gutter="15" align="middle">
        <el-col :span="5">
          <el-date-picker v-model="dateRange" type="daterange" range-separator="至" start-placeholder="开始日期" end-placeholder="结束日期" style="width: 100%;" />
        </el-col>
        <el-col :span="3">
          <el-select v-model="filterRisk" placeholder="风险等级" clearable style="width:100%">
            <el-option label="正常" :value="0" />
            <el-option label="低风险" :value="1" />
            <el-option label="中风险" :value="2" />
            <el-option label="高风险" :value="3" />
          </el-select>
        </el-col>
        <el-col :span="3">
          <el-select v-model="filterSource" placeholder="数据来源" clearable style="width:100%">
            <el-option v-for="s in sourceList" :key="s" :label="s" :value="s" />
          </el-select>
        </el-col>
        <el-col :span="3">
          <el-button type="primary" @click="refreshData"><el-icon><Search /></el-icon> 查询</el-button>
        </el-col>
        <el-col :span="4">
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
        <el-input v-model="chatQuestion" placeholder="试试提问：本月高风险案件有多少？" style="flex: 1;" @keyup.enter="askAI" />
        <el-button type="primary" @click="askAI" :loading="chatLoading">提问</el-button>
      </div>
      <div v-if="chatAnswer" class="ai-answer">
        <p>{{ chatAnswer }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'
import { aiChat, getChartData, exportCases, getCaseSources } from '../api'

const dateRange = ref([])
const filterRisk = ref('')
const filterSource = ref('')
const sourceList = ref([])

watch(filterSource, (newVal) => {
  if (newVal) {
    initCharts()
  }
})
const chatQuestion = ref('')
const chatAnswer = ref('')
const chatLoading = ref(false)

const trendChartRef = ref()
const ageChartRef = ref()
const hospitalChartRef = ref()
const statusChartRef = ref()
let charts = []

const loadSources = async () => {
  try {
    const res = await getCaseSources()
    sourceList.value = res.data || []
  } catch {}
}

const initCharts = async () => {
  // 未选择来源时不加载
  if (!filterSource.value) {
    return
  }
  // 构建筛选参数
  const params = { sourceFile: filterSource.value }
  if (filterRisk.value !== '' && filterRisk.value !== null) {
    params.riskLevel = filterRisk.value
  }
  if (dateRange.value && dateRange.value.length === 2) {
    params.startDate = dateRange.value[0]
    params.endDate = dateRange.value[1]
  }

  // 趋势图
  const trendChart = echarts.init(trendChartRef.value)
  try {
    const trendRes = await getChartData({ type: 'trend', ...params })
    if (trendRes.data.length > 0) {
      trendChart.setOption({
        tooltip: { trigger: 'axis' },
        legend: { data: ['案件量', '欺诈率'], textStyle: { color: '#8899aa' } },
        grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
        xAxis: {
          type: 'category', data: trendRes.data.map(d => d.month),
          axisLine: { lineStyle: { color: '#2a3a5a' } },
          axisLabel: { color: '#8899aa' }
        },
        yAxis: [
          { type: 'value', name: '案件量', axisLabel: { color: '#8899aa' }, splitLine: { lineStyle: { color: 'rgba(42,58,90,0.5)' } } },
          { type: 'value', name: '欺诈率%', axisLabel: { color: '#8899aa' }, splitLine: { show: false } }
        ],
        series: [
          { name: '案件量', type: 'bar', data: trendRes.data.map(d => d.caseCount), itemStyle: { color: '#0096ff', borderRadius: [4,4,0,0] } },
          { name: '欺诈率', type: 'line', yAxisIndex: 1, data: trendRes.data.map(d => d.fraudRate), lineStyle: { color: '#ff6432' }, itemStyle: { color: '#ff6432' } }
        ]
      })
    } else {
      trendChart.setOption({ title: { text: '暂无数据', textStyle: { color: '#8899aa' } } })
    }
  } catch { trendChart.setOption({ title: { text: '暂无数据', textStyle: { color: '#8899aa' } } }) }
  charts.push(trendChart)

  // 年龄段分布
  const ageChart = echarts.init(ageChartRef.value)
  try {
    const ageRes = await getChartData({ type: 'age', ...params })
    if (ageRes.data.length > 0) {
      ageChart.setOption({
        tooltip: { trigger: 'axis' },
        legend: { data: ['总数', '风险数'], textStyle: { color: '#8899aa' } },
        grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
        xAxis: { type: 'category', data: ageRes.data.map(d => d.name), axisLabel: { color: '#8899aa' } },
        yAxis: { type: 'value', axisLabel: { color: '#8899aa' }, splitLine: { lineStyle: { color: 'rgba(42,58,90,0.5)' } } },
        series: [
          { name: '总数', type: 'bar', data: ageRes.data.map(d => d.total), itemStyle: { color: '#0096ff', borderRadius: [4,4,0,0] } },
          { name: '风险数', type: 'bar', data: ageRes.data.map(d => d.riskCount), itemStyle: { color: '#ff6432', borderRadius: [4,4,0,0] } }
        ]
      })
    } else {
      ageChart.setOption({ title: { text: '暂无数据', textStyle: { color: '#8899aa' } } })
    }
  } catch { ageChart.setOption({ title: { text: '暂无数据', textStyle: { color: '#8899aa' } } }) }
  charts.push(ageChart)

  // 医院对比
  const hospitalChart = echarts.init(hospitalChartRef.value)
  try {
    const hospitalRes = await getChartData({ type: 'hospital', ...params })
    if (hospitalRes.data.length > 0) {
      hospitalChart.setOption({
        tooltip: { trigger: 'axis' },
        legend: { data: ['总数', '风险数'], textStyle: { color: '#8899aa' } },
        grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
        xAxis: { type: 'category', data: hospitalRes.data.map(d => d.name), axisLabel: { color: '#8899aa', rotate: 20 } },
        yAxis: { type: 'value', axisLabel: { color: '#8899aa' }, splitLine: { lineStyle: { color: 'rgba(42,58,90,0.5)' } } },
        series: [
          { name: '总数', type: 'bar', data: hospitalRes.data.map(d => d.total), itemStyle: { color: '#0096ff', borderRadius: [4,4,0,0] } },
          { name: '风险数', type: 'bar', data: hospitalRes.data.map(d => d.riskCount), itemStyle: { color: '#ff6432', borderRadius: [4,4,0,0] } }
        ]
      })
    } else {
      hospitalChart.setOption({ title: { text: '暂无数据', textStyle: { color: '#8899aa' } } })
    }
  } catch { hospitalChart.setOption({ title: { text: '暂无数据', textStyle: { color: '#8899aa' } } }) }
  charts.push(hospitalChart)

  // 状态统计
  const statusChart = echarts.init(statusChartRef.value)
  try {
    const statusRes = await getChartData({ type: 'status', ...params })
    if (statusRes.data.length > 0) {
      const colors = ['#909399', '#409EFF', '#E6A23C', '#67C23A', '#F56C6C', '#00d4ff']
      statusChart.setOption({
        tooltip: {
          trigger: 'item',
          textStyle: { color: '#e0e6ed', fontSize: 13 },
          backgroundColor: 'rgba(10, 22, 40, 0.95)',
          borderColor: 'rgba(0, 150, 255, 0.3)'
        },
        legend: {
          bottom: '0%',
          textStyle: { color: '#c0d0e0', fontSize: 12 },
          itemGap: 18,
          itemWidth: 14,
          itemHeight: 12
        },
        series: [{
          type: 'pie',
          radius: ['35%', '55%'],
          center: ['50%', '42%'],
          avoidLabelOverlap: true,
          itemStyle: { borderRadius: 6, borderColor: '#0a1628', borderWidth: 2 },
          data: statusRes.data.map((d, i) => ({ value: d.value, name: d.name, itemStyle: { color: colors[i % colors.length] } })),
          label: { show: false },
          labelLine: { show: false },
          emphasis: { label: { show: false } }
        }]
      })
    } else {
      statusChart.setOption({ title: { text: '暂无数据', textStyle: { color: '#8899aa' } } })
    }
  } catch { statusChart.setOption({ title: { text: '暂无数据', textStyle: { color: '#8899aa' } } }) }
  charts.push(statusChart)
}

const refreshData = async () => {
  // 重新加载图表
  charts.forEach(c => { try { c.dispose() } catch {} })
  charts = []
  await initCharts()
  ElMessage.success('数据已刷新')
}

const exportReport = async () => {
  try {
    const res = await exportCases()
    const url = window.URL.createObjectURL(new Blob([res]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'visualization_report.xlsx')
    document.body.appendChild(link)
    link.click()
    link.remove()
    ElMessage.success('报表导出成功')
  } catch {
    ElMessage.error('报表导出失败')
  }
}

const askAI = async () => {
  if (!chatQuestion.value.trim()) return
  chatLoading.value = true
  try {
    const res = await aiChat({ question: chatQuestion.value })
    chatAnswer.value = res.data.answer
  } catch {
    chatAnswer.value = '查询失败，请稍后重试'
  } finally {
    chatLoading.value = false
  }
}

const handleResize = () => charts.forEach(c => c?.resize())

onMounted(() => {
  loadSources()
  initCharts()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  try { charts.forEach(c => c?.dispose()) } catch {}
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
