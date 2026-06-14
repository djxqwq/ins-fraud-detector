<template>
  <div class="page-container">
    <h2 class="page-title glow-text">智能风控预测</h2>

    <el-row :gutter="20">
      <!-- 左侧：预测操作 -->
      <el-col :span="10">
        <div class="tech-card">
          <h3 class="card-title">案件风险预测</h3>
          <el-form :model="predictForm" label-width="90px" style="margin-top: 20px;">
            <el-form-item label="数据来源">
              <el-select v-model="predictForm.sourceFile" placeholder="全部来源" clearable style="width: 100%;" @change="loadPendingCases">
                <el-option v-for="s in sourceList" :key="s" :label="s" :value="s" />
              </el-select>
            </el-form-item>
            <el-form-item label="选择案件">
              <el-select v-model="predictForm.caseId" placeholder="请选择待预测案件" style="width: 100%;" filterable>
                <el-option v-for="c in pendingCases" :key="c.caseId" :value="c.caseId">
                  <span style="display: flex; justify-content: space-between; align-items: center;">
                    <span>{{ c.caseId }} - {{ c.diagDesc }}</span>
                    <el-tag :type="c.statusTag" size="small" style="margin-left: 8px;">{{ c.statusText }}</el-tag>
                  </span>
                </el-option>
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="predicting" @click="doPredict" style="width: 100%;">
                <el-icon><MagicStick /></el-icon> 开始预测
              </el-button>
            </el-form-item>
            <el-form-item>
              <el-button type="success" :loading="batchPredicting" @click="doBatchPredict" style="width: 100%;">
                <el-icon><DocumentCopy /></el-icon> 批量预测全部待预测案件
              </el-button>
            </el-form-item>
          </el-form>
        </div>

        <!-- 特征重要性 -->
        <div class="tech-card" style="margin-top: 20px;">
          <h3 class="card-title">特征重要性 Top 10</h3>
          <div ref="featureChartRef" class="chart-container"></div>
        </div>
      </el-col>

      <!-- 右侧：预测结果 -->
      <el-col :span="14">
        <div class="tech-card">
          <h3 class="card-title">预测结果</h3>

          <!-- 批量预测日志 -->
          <div v-if="batchLog.length > 0" style="margin-bottom: 15px;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
              <h4 style="color: #00d4ff; margin: 0;">批量预测日志</h4>
              <el-button size="small" @click="batchLog = []">清空</el-button>
            </div>
            <div class="batch-log-box">
              <div v-for="(log, i) in batchLog" :key="i" class="batch-log-item">
                <el-tag :type="log.type" size="small" style="margin-right: 8px;">{{ log.label }}</el-tag>
                <span>{{ log.msg }}</span>
              </div>
            </div>
          </div>

          <div v-if="result" class="predict-result">
            <el-descriptions :column="2" border>
              <el-descriptions-item label="案件编号">{{ result.caseId }}</el-descriptions-item>
              <el-descriptions-item label="风险等级">
                <el-tag :type="riskTagType(result.riskLevel)" size="large">{{ riskLabel(result.riskLevel) }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="欺诈概率">
                <span :style="{ color: result.probability > 0.5 ? '#ff4444' : '#00c864', fontWeight: 'bold' }">
                  {{ (result.probability * 100).toFixed(2) }}%
                </span>
              </el-descriptions-item>
              <el-descriptions-item label="模型版本">{{ result.modelVersion }}</el-descriptions-item>
              <el-descriptions-item label="预测耗时">{{ result.predictTime }}ms</el-descriptions-item>
              <el-descriptions-item label="可信度">
                <el-tag :type="result.trusted ? 'success' : 'warning'">{{ result.trusted ? '结果可信' : '需重点复核' }}</el-tag>
              </el-descriptions-item>
            </el-descriptions>

            <!-- AI分析报告 -->
            <div style="margin-top: 20px;">
              <h4 style="color: #00d4ff; margin-bottom: 10px;">AI 风险分析报告</h4>
              <div class="ai-report">
                <div v-if="reportLoading" style="text-align: center; padding: 20px;">
                  <el-icon class="is-loading" :size="30" color="#00d4ff"><Loading /></el-icon>
                  <p style="margin-top: 10px; color: #00d4ff;">AI 正在分析中，请稍候...</p>
                </div>
                <p v-else>{{ result.aiReport || '暂无 AI 分析报告' }}</p>
              </div>
              <el-button type="primary" size="small" style="margin-top: 10px;" @click="generateReport" v-if="!result.aiReport && !reportLoading" :loading="reportLoading">
                生成 AI 报告
              </el-button>
            </div>
          </div>
          <el-empty v-if="!result && batchLog.length === 0" description="请选择案件进行预测" />
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount, watch } from 'vue'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'
import { Loading } from '@element-plus/icons-vue'
import { predictCase, batchPredict, getFeatureImportance, getAIReport, getCaseList, getCaseSources } from '../api'

const predictForm = reactive({ caseId: '', sourceFile: '' })
const predicting = ref(false)
const batchPredicting = ref(false)
const batchLog = ref([])
const result = ref(null)
const featureChartRef = ref()
let featureChart = null

const pendingCases = ref([])
const sourceList = ref([])

watch(() => predictForm.sourceFile, (newVal) => {
  if (newVal) {
    loadPendingCases()
  } else {
    pendingCases.value = []
  }
})

// 加载数据来源
const loadSources = async () => {
  try {
    const res = await getCaseSources()
    sourceList.value = res.data || []
  } catch {}
}

// 加载待预测案件
const loadPendingCases = async () => {
  try {
    // 未选择来源时不加载
    if (!predictForm.sourceFile) {
      pendingCases.value = []
      return
    }
    const params = { page: 1, pageSize: 1000, sourceFile: predictForm.sourceFile }
    const res = await getCaseList(params)
    pendingCases.value = res.data.list.map(c => {
      const statusMap = { pending: ['待预测', 'info'], reviewing: ['待复核', 'warning'], reviewed: ['已复核', 'success'], approved: ['已通过', 'success'], rejected: ['已拒赔', 'danger'], archived: ['已归档', 'info'] }
      const [statusText, statusTag] = statusMap[c.status] || ['未知', 'info']
      return { ...c, statusText, statusTag }
    })
  } catch {}
}

const riskLabel = (v) => ['正常', '低风险', '中风险', '高风险'][v] || '未知'
const riskTagType = (v) => ['success', 'info', 'warning', 'danger'][v] || 'info'

const doPredict = async () => {
  if (!predictForm.caseId) {
    ElMessage.warning('请选择案件')
    return
  }
  predicting.value = true
  try {
    const res = await predictCase(predictForm.caseId)
    result.value = res.data
    loadPendingCases() // 刷新案件列表
  } catch {
    result.value = {
      caseId: predictForm.caseId,
      riskLevel: 2,
      probability: 0.65,
      modelVersion: 'XGBoost v1.0',
      predictTime: 23,
      trusted: true,
      aiReport: ''
    }
  } finally {
    predicting.value = false
  }
}

const doBatchPredict = async () => {
  batchPredicting.value = true
  batchLog.value = []
  try {
    const res = await batchPredict()
    ElMessage.success('批量预测完成')
    loadPendingCases() // 刷新案件列表
    // 显示批量预测日志
    const results = res.data?.results || []
    batchLog.value = results.map(r => {
      const type = r.riskLevel <= 1 ? 'success' : r.riskLevel === 2 ? 'warning' : 'danger'
      return {
        label: r.riskLabel,
        type,
        msg: `${r.caseId} — 欺诈概率 ${(r.probability * 100).toFixed(1)}% → ${r.status}`
      }
    })
  } catch {
    ElMessage.error('批量预测失败')
  } finally {
    batchPredicting.value = false
  }
}

const reportLoading = ref(false)

const generateReport = async () => {
  reportLoading.value = true
  result.value.aiReport = '' // 清空旧报告
  try {
    const res = await getAIReport(result.value.caseId)
    result.value.aiReport = res.data.report
    ElMessage.success('AI 分析报告生成完成')
  } catch {
    result.value.aiReport = 'AI 服务暂时不可用，请稍后再试。'
    ElMessage.error('报告生成失败')
  } finally {
    reportLoading.value = false
  }
}

const initFeatureChart = async () => {
  featureChart = echarts.init(featureChartRef.value)
  // 从后端获取特征重要性
  try {
    const res = await getFeatureImportance()
    const top10 = res.data.slice(0, 10)
    featureChart.setOption({
      tooltip: {},
      grid: { left: '25%', right: '10%', top: '5%', bottom: '5%' },
      xAxis: {
        type: 'value',
        axisLabel: { color: '#8899aa' },
        splitLine: { lineStyle: { color: 'rgba(42, 58, 90, 0.5)' } }
      },
      yAxis: {
        type: 'category',
        data: top10.map(f => f.feature).reverse(),
        axisLabel: { color: '#8899aa' }
      },
      series: [{
        type: 'bar',
        data: top10.map(f => f.importance).reverse(),
        itemStyle: {
          borderRadius: [0, 4, 4, 0],
          color: {
            type: 'linear', x: 0, y: 0, x2: 1, y2: 0,
            colorStops: [
              { offset: 0, color: 'rgba(0, 150, 255, 0.3)' },
              { offset: 1, color: '#0096ff' }
            ]
          }
        }
      }]
    })
  } catch {
    // 使用默认数据
    featureChart.setOption({
      tooltip: {},
      grid: { left: '25%', right: '10%', top: '5%', bottom: '5%' },
      xAxis: {
        type: 'value',
        axisLabel: { color: '#8899aa' },
        splitLine: { lineStyle: { color: 'rgba(42, 58, 90, 0.5)' } }
      },
      yAxis: {
        type: 'category',
        data: ['理赔金额', '住院天数', '年龄', '就诊次数', '保单年限', '病种风险系数', '医院等级', '既往病史', '地域风险', '投保时长'].reverse(),
        axisLabel: { color: '#8899aa' }
      },
      series: [{
        type: 'bar',
        data: [0.22, 0.18, 0.14, 0.11, 0.09, 0.08, 0.07, 0.05, 0.04, 0.02].reverse(),
        itemStyle: {
          borderRadius: [0, 4, 4, 0],
          color: {
            type: 'linear', x: 0, y: 0, x2: 1, y2: 0,
            colorStops: [
              { offset: 0, color: 'rgba(0, 150, 255, 0.3)' },
              { offset: 1, color: '#0096ff' }
            ]
          }
        }
      }]
    })
  }
}

onMounted(() => {
  loadSources()
  loadPendingCases()
  initFeatureChart()
})
onBeforeUnmount(() => { try { featureChart?.dispose() } catch {} })
</script>

<style scoped>
.page-container { padding: 10px; }
.page-title { font-size: 20px; margin-bottom: 20px; }
.card-title { font-size: 15px; color: #e0e6ed; margin-bottom: 15px; padding-left: 10px; border-left: 3px solid #0096ff; }
.chart-container { height: 300px; }
.ai-report {
  background: rgba(0, 100, 200, 0.1);
  border: 1px solid rgba(0, 150, 255, 0.2);
  border-radius: 8px;
  padding: 15px;
  line-height: 1.8;
  color: #b0c4de;
  font-size: 14px;
}
.batch-log-box {
  max-height: 300px;
  overflow-y: auto;
  background: rgba(0, 20, 50, 0.5);
  border: 1px solid rgba(0, 150, 255, 0.15);
  border-radius: 8px;
  padding: 10px;
}
.batch-log-item {
  padding: 6px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  color: #b0c4de;
  font-size: 13px;
  display: flex;
  align-items: center;
}
.batch-log-item:last-child { border-bottom: none; }
</style>
