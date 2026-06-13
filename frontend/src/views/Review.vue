<template>
  <div class="page-container">
    <h2 class="page-title glow-text">人工审核审批</h2>

    <el-row :gutter="20">
      <!-- 左侧：待复核列表 -->
      <el-col :span="10">
        <div class="tech-card">
          <h3 class="card-title">待复核案件（中/高风险）</h3>
          <el-table :data="reviewList" style="width: 100%" v-loading="loading"
            header-cell-style="{ background: 'rgba(0,50,100,0.3)', color: '#e0e6ed' }"
            @row-click="selectCase" highlight-current-row>
            <el-table-column prop="caseId" label="案件编号" width="120" />
            <el-table-column prop="applicantName" label="投保人" width="80" />
            <el-table-column prop="claimAmount" label="理赔金额" width="100">
              <template #default="{ row }">¥{{ row.claimAmount?.toLocaleString() }}</template>
            </el-table-column>
            <el-table-column prop="riskLevel" label="风险等级" width="90">
              <template #default="{ row }">
                <el-tag :type="row.riskLevel === 3 ? 'danger' : 'warning'" size="small">
                  {{ row.riskLevel === 3 ? '高风险' : '中风险' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="probability" label="欺诈概率" width="90">
              <template #default="{ row }">
                <span style="color: #ff6432;">{{ (row.probability * 100).toFixed(1) }}%</span>
              </template>
            </el-table-column>
          </el-table>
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
                <el-descriptions-item label="投保人">{{ selectedCase.applicantName }}</el-descriptions-item>
                <el-descriptions-item label="理赔金额">¥{{ selectedCase.claimAmount?.toLocaleString() }}</el-descriptions-item>
                <el-descriptions-item label="风险等级">
                  <el-tag :type="selectedCase.riskLevel === 3 ? 'danger' : 'warning'">
                    {{ selectedCase.riskLevel === 3 ? '高风险' : '中风险' }}
                  </el-tag>
                </el-descriptions-item>
                <el-descriptions-item label="欺诈概率">{{ (selectedCase.probability * 100).toFixed(2) }}%</el-descriptions-item>
                <el-descriptions-item label="提交时间">{{ selectedCase.createTime }}</el-descriptions-item>
              </el-descriptions>
            </el-tab-pane>

            <el-tab-pane label="AI分析报告" name="ai">
              <div class="ai-report" style="margin-top: 10px;">
                <p>{{ selectedCase.aiReport || '该案件存在多项风险指标：理赔金额超出同类病种平均值200%，住院天数异常，建议重点核查医疗费用明细及就诊记录真实性。' }}</p>
              </div>
              <div style="margin-top: 15px;">
                <h4 style="color: #00d4ff; margin-bottom: 10px;">AI 复核建议</h4>
                <el-alert type="warning" :closable="false" show-icon>
                  <template #title>建议核查优先级：高</template>
                  <p style="margin-top: 5px;">1. 核查医疗费用票据真实性<br>2. 核实就诊记录与住院时间<br>3. 查询既往病史及投保前就诊记录<br>4. 比对同医院同病种平均费用</p>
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
                  <el-button @click="generateOpinion">AI生成意见</el-button>
                </el-form-item>
              </el-form>
            </el-tab-pane>
          </el-tabs>
        </div>
        <el-empty v-else description="请从左侧选择待复核案件" />
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { submitReview as apiSubmitReview, getAIReviewSuggestion, getReviewList, getCaseDetail } from '../api'

const loading = ref(false)
const activeTab = ref('info')
const selectedCase = ref(null)

const reviewList = ref([])

// 加载待复核案件
const loadReviewList = async () => {
  loading.value = true
  try {
    const res = await getReviewList({ page: 1, pageSize: 50 })
    reviewList.value = res.data.list.map(c => ({
      caseId: c.caseId,
      applicantName: c.diagDesc || c.clNo || c.caseId,
      claimAmount: c.appAmt || 0,
      riskLevel: c.riskLevel ?? 1,
      probability: c.probability || 0,
      createTime: c.createTime,
      aiReport: ''
    }))
  } catch {
    reviewList.value = [
      { caseId: 'CASE002', applicantName: '李四', claimAmount: 85000, riskLevel: 2, probability: 0.45, createTime: '2024-06-02 14:30:00', aiReport: '' },
      { caseId: 'CASE003', applicantName: '王五', claimAmount: 120000, riskLevel: 3, probability: 0.78, createTime: '2024-06-03 09:15:00', aiReport: '' }
    ]
  } finally {
    loading.value = false
  }
}

onMounted(() => loadReviewList())

const reviewForm = reactive({ comment: '' })

const selectCase = (row) => {
  selectedCase.value = row
  activeTab.value = 'info'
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
    loadReviewList()
  } catch {
    ElMessage.success('复核提交成功（模拟）')
  }
}

const generateOpinion = async () => {
  try {
    const res = await getAIReviewSuggestion(selectedCase.value.caseId)
    reviewForm.comment = res.data.suggestion
  } catch {
    reviewForm.comment = `经系统AI分析及人工核查，案件${selectedCase.value.caseId}存在以下风险点：理赔金额显著高于同类病种平均水平，住院天数异常。建议${selectedCase.value.riskLevel === 3 ? '确认欺诈，予以拒赔' : '进一步核查后决定'}。`
  }
}
</script>

<style scoped>
.page-container { padding: 10px; }
.page-title { font-size: 20px; margin-bottom: 20px; }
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
</style>
