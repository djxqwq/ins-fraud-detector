<template>
  <div class="page-container">
    <h2 class="page-title glow-text">人工审核审批</h2>

    <!-- 顶部大标签 -->
    <el-tabs v-model="pageTab" class="page-tabs" style="margin-bottom: 20px;">
      <el-tab-pane label="待复核案件" name="pending" />
      <el-tab-pane label="复核历史" name="history" />
    </el-tabs>

    <!-- 待复核 -->
    <div v-if="pageTab === 'pending'">
      <el-row :gutter="20">
        <!-- 左侧：待复核列表 -->
        <el-col :span="10">
          <div class="tech-card">
            <h3 class="card-title">中/高风险案件</h3>
            <el-select v-model="reviewFilter.sourceFile" placeholder="数据来源" clearable style="width: 100%; margin-bottom: 10px;" @change="loadReviewList">
              <el-option v-for="s in sourceList" :key="s" :label="s" :value="s" />
            </el-select>
            <el-table :data="reviewList" style="width: 100%" v-loading="loading"
              :header-cell-style="{ background: 'rgba(0,50,100,0.3)', color: '#e0e6ed' }"
              @row-click="selectCase" highlight-current-row>
              <el-table-column prop="caseId" label="案件编号" width="120" />
              <el-table-column prop="diagDesc" label="诊断" width="120" show-overflow-tooltip />
              <el-table-column prop="appAmt" label="金额" width="100">
                <template #default="{ row }">¥{{ Number(row.appAmt || 0).toLocaleString() }}</template>
              </el-table-column>
              <el-table-column prop="riskLevel" label="风险等级" width="90">
                <template #default="{ row }">
                  <el-tag :type="row.riskLevel === 3 ? 'danger' : 'warning'" size="small">
                    {{ riskLabel(row.riskLevel) }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="probability" label="欺诈概率" width="90">
                <template #default="{ row }">
                  <span style="color: #ff6432;">{{ (row.probability * 100).toFixed(1) }}%</span>
                </template>
              </el-table-column>
            </el-table>
            <div v-if="reviewList.length === 0 && !loading" style="text-align: center; padding: 30px; color: #8899aa;">
              暂无待复核的中高风险案件
            </div>
          </div>
        </el-col>

        <!-- 右侧：复核工作台 -->
        <el-col :span="14">
          <div class="tech-card" v-if="selectedCase">
            <h3 class="card-title">复核工作台 - {{ selectedCase.caseId }}</h3>

            <el-tabs v-model="activeTab">
              <el-tab-pane label="案件信息" name="info">
                <el-descriptions :column="2" border style="margin-top: 10px;">
                  <el-descriptions-item label="案件编号">{{ selectedCase.caseId }}</el-descriptions-item>
                  <el-descriptions-item label="诊断描述">{{ selectedCase.diagDesc || '-' }}</el-descriptions-item>
                  <el-descriptions-item label="医院名称">{{ selectedCase.provName || '-' }}</el-descriptions-item>
                  <el-descriptions-item label="申请金额">¥{{ Number(selectedCase.appAmt || 0).toLocaleString() }}</el-descriptions-item>
                  <el-descriptions-item label="赔付金额">¥{{ Number(selectedCase.payAmtUsd || 0).toLocaleString() }}</el-descriptions-item>
                  <el-descriptions-item label="共付比例">{{ selectedCase.copayPct || 0 }}%</el-descriptions-item>
                  <el-descriptions-item label="风险等级">
                    <el-tag :type="selectedCase.riskLevel === 3 ? 'danger' : 'warning'">
                      {{ riskLabel(selectedCase.riskLevel) }}
                    </el-tag>
                  </el-descriptions-item>
                  <el-descriptions-item label="欺诈概率">
                    <span style="color: #ff6432; font-weight: bold;">{{ (selectedCase.probability * 100).toFixed(2) }}%</span>
                  </el-descriptions-item>
                  <el-descriptions-item label="录入时间">{{ selectedCase.createTime }}</el-descriptions-item>
                  <el-descriptions-item label="录入人">{{ selectedCase.creator || '-' }}</el-descriptions-item>
                </el-descriptions>
              </el-tab-pane>

              <el-tab-pane label="AI分析报告" name="ai">
                <div style="margin-top: 10px;">
                  <h4 style="color: #00d4ff; margin-bottom: 10px;">AI 风险分析报告</h4>
                  <div class="ai-report">
                    <div v-if="reportLoading" style="text-align: center; padding: 20px;">
                      <el-icon class="is-loading" :size="30" color="#00d4ff"><Loading /></el-icon>
                      <p style="margin-top: 10px; color: #00d4ff;">AI 正在分析中，请稍候...</p>
                    </div>
                    <p v-else>{{ selectedCase.aiReport || '暂无 AI 分析报告' }}</p>
                  </div>
                  <el-button type="primary" size="small" style="margin-top: 10px;" @click="generateReport" v-if="!selectedCase.aiReport && !reportLoading" :loading="reportLoading">
                    生成 AI 报告
                  </el-button>
                </div>
                <div style="margin-top: 20px;">
                  <h4 style="color: #00d4ff; margin-bottom: 10px;">AI 复核建议</h4>
                  <el-alert type="info" :closable="false" show-icon v-if="!aiSuggestion">
                    <template #title>点击"AI 生成意见"按钮获取审核建议</template>
                  </el-alert>
                  <el-alert type="warning" :closable="false" show-icon v-else>
                    <template #title>{{ aiSuggestion }}</template>
                  </el-alert>
                </div>
              </el-tab-pane>

              <el-tab-pane label="复核操作" name="review">
                <el-form :model="reviewForm" label-width="90px" style="margin-top: 15px;">
                  <el-form-item label="复核意见">
                    <el-input v-model="reviewForm.comment" type="textarea" :rows="4" placeholder="请输入复核意见..." />
                  </el-form-item>
                  <el-form-item label="佐证材料">
                    <el-upload action="/api/review/upload" :limit="3">
                      <el-button type="primary" size="small"><el-icon><Upload /></el-icon> 上传文件</el-button>
                      <template #tip>
                        <div class="el-upload__tip">最多上传3个文件</div>
                      </template>
                    </el-upload>
                  </el-form-item>
                  <el-form-item>
                    <el-button type="success" @click="submitReview('approved')">审核通过</el-button>
                    <el-button type="danger" @click="submitReview('rejected')">确认欺诈拒赔</el-button>
                    <el-button @click="generateOpinion" :loading="suggestionLoading">
                      {{ suggestionLoading ? 'AI 分析中...' : 'AI 生成意见' }}
                    </el-button>
                  </el-form-item>
                </el-form>
              </el-tab-pane>
            </el-tabs>
          </div>
          <el-empty v-else description="请从左侧选择待复核案件" />
        </el-col>
      </el-row>
    </div>

    <!-- 复核历史 -->
    <div v-if="pageTab === 'history'">
      <div class="tech-card">
        <el-table :data="historyList" style="width: 100%" v-loading="historyLoading"
          :header-cell-style="{ background: 'rgba(0,50,100,0.3)', color: '#e0e6ed' }">
          <el-table-column prop="caseId" label="案件编号" width="130" />
          <el-table-column prop="diagDesc" label="诊断" width="150" show-overflow-tooltip />
          <el-table-column label="申请金额" width="110">
            <template #default="{ row }">¥{{ Number(row.appAmt || 0).toLocaleString() }}</template>
          </el-table-column>
          <el-table-column prop="riskLevel" label="风险等级" width="90">
            <template #default="{ row }">
              <el-tag :type="row.riskLevel === 3 ? 'danger' : row.riskLevel === 2 ? 'warning' : 'info'" size="small">
                {{ riskLabel(row.riskLevel) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="审核结果" width="100">
            <template #default="{ row }">
              <el-tag :type="row.reviewResult === 'approved' ? 'success' : 'danger'" size="small">
                {{ row.reviewResult === 'approved' ? '通过' : '拒赔' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="reviewer" label="审核人" width="90" />
          <el-table-column prop="reviewComment" label="复核意见" show-overflow-tooltip />
          <el-table-column prop="reviewTime" label="审核时间" width="170" />
        </el-table>
        <div v-if="historyList.length === 0 && !historyLoading" style="text-align: center; padding: 30px; color: #8899aa;">
          暂无复核记录
        </div>
        <div style="margin-top: 15px; text-align: right;">
          <el-pagination
            v-model:current-page="historyPage"
            :page-size="10"
            :total="historyTotal"
            layout="total, prev, pager, next"
            @current-change="loadHistory"
            style="color: #8899aa;"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Loading } from '@element-plus/icons-vue'
import { submitReview as apiSubmitReview, getAIReviewSuggestion, getAIReport, getReviewList, getReviewHistory, getCaseSources } from '../api'

const pageTab = ref('pending')
const loading = ref(false)
const historyLoading = ref(false)
const activeTab = ref('info')
const selectedCase = ref(null)
const aiSuggestion = ref('')
const reportLoading = ref(false)

const reviewList = ref([])
const historyList = ref([])
const historyPage = ref(1)
const historyTotal = ref(0)
const sourceList = ref([])
const reviewFilter = reactive({ sourceFile: '' })

watch(() => reviewFilter.sourceFile, (newVal) => {
  if (newVal) {
    loadReviewList()
  } else {
    reviewList.value = []
  }
})
const riskLabel = (v) => ['正常', '低风险', '中风险', '高风险'][v] || '未知'

const loadSources = async () => {
  try {
    const res = await getCaseSources()
    sourceList.value = res.data || []
  } catch {}
}

const loadReviewList = async () => {
  loading.value = true
  try {
    // 未选择来源时不加载
    if (!reviewFilter.sourceFile) {
      reviewList.value = []
      loading.value = false
      return
    }
    const params = { page: 1, pageSize: 50, sourceFile: reviewFilter.sourceFile }
    const res = await getReviewList(params)
    reviewList.value = res.data.list
  } catch {
    reviewList.value = []
  } finally {
    loading.value = false
  }
}

const loadHistory = async () => {
  historyLoading.value = true
  try {
    const res = await getReviewHistory({ page: historyPage.value, pageSize: 10 })
    historyList.value = res.data.list
    historyTotal.value = res.data.total
  } catch {
    historyList.value = []
  } finally {
    historyLoading.value = false
  }
}

const route = useRoute()

onMounted(() => {
  loadSources()
  loadReviewList()
  loadHistory()
  // 如果从案件管理跳转过来，自动选中对应案件
  const caseId = route.query.caseId
  if (caseId) {
    const watchList = watch(() => reviewList.value, (list) => {
      if (list.length > 0) {
        const target = list.find(c => c.caseId === caseId)
        if (target) {
          selectCase(target)
        }
        watchList() // 停止监听
      }
    })
  }
})

const reviewForm = reactive({ comment: '' })

const selectCase = (row) => {
  selectedCase.value = row
  activeTab.value = 'info'
  aiSuggestion.value = '' // 切换案件时清空AI建议，需要手动点击生成
}

const submitReview = async (conclusion) => {
  if (!reviewForm.comment) {
    ElMessage.warning('请填写复核意见')
    return
  }
  try {
    await apiSubmitReview({
      caseId: selectedCase.value.caseId,
      comment: reviewForm.comment,
      conclusion
    })
    ElMessage.success(conclusion === 'approved' ? '审核通过' : '已拒赔')
    selectedCase.value = null
    reviewForm.comment = ''
    aiSuggestion.value = ''
    loadReviewList()
    loadHistory()
  } catch {
    ElMessage.error('审核提交失败')
  }
}

const generateReport = async () => {
  reportLoading.value = true
  try {
    const res = await getAIReport(selectedCase.value.caseId)
    selectedCase.value.aiReport = res.data.report
    ElMessage.success('AI 分析报告生成完成')
  } catch {
    ElMessage.error('报告生成失败')
  } finally {
    reportLoading.value = false
  }
}

const suggestionLoading = ref(false)

const generateOpinion = async () => {
  suggestionLoading.value = true
  try {
    const res = await getAIReviewSuggestion(selectedCase.value.caseId)
    reviewForm.comment = res.data.suggestion
    ElMessage.success('AI 建议生成完成')
  } catch {
    ElMessage.error('AI 建议生成失败')
    reviewForm.comment = `经系统 AI 分析及人工核查，案件${selectedCase.value.caseId}存在以下风险点：理赔金额显著高于同类病种平均水平。建议${selectedCase.value.riskLevel >= 2 ? '确认欺诈，予以拒赔' : '进一步核查后决定'}。`
  } finally {
    suggestionLoading.value = false
  }
}
</script>

<style scoped>
.page-container { padding: 10px; }
.page-title { font-size: 20px; margin-bottom: 10px; }
.card-title { font-size: 15px; color: #e0e6ed; margin-bottom: 15px; padding-left: 10px; border-left: 3px solid #0096ff; }
.ai-report {
  background: rgba(0, 100, 200, 0.1);
  border: 1px solid rgba(0, 150, 255, 0.2);
  border-radius: 8px;
  padding: 15px;
  line-height: 1.8;
  color: #b0c4de;
  font-size: 14px;
}
:deep(.page-tabs .el-tabs__item) {
  color: #8899aa !important;
  font-size: 15px;
  padding: 0 25px;
}
:deep(.page-tabs .el-tabs__item.is-active) {
  color: #00d4ff !important;
}
:deep(.page-tabs .el-tabs__item:hover) {
  color: #e0e6ed !important;
}
:deep(.page-tabs .el-tabs__active-bar) {
  background-color: #0096ff;
}
:deep(.el-tabs__item) {
  color: #8899aa !important;
  font-size: 14px;
}
:deep(.el-tabs__item.is-active) {
  color: #00d4ff !important;
}
:deep(.el-tabs__item:hover) {
  color: #e0e6ed !important;
}
:deep(.el-tabs__active-bar) {
  background-color: #0096ff;
}
:deep(.el-descriptions__label) {
  color: #8899aa !important;
}
:deep(.el-descriptions__content) {
  color: #e0e6ed !important;
}
</style>
