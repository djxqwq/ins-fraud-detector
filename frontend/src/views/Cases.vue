<template>
  <div class="page-container">
    <h2 class="page-title glow-text">案件管理</h2>

    <!-- 操作栏 -->
    <div class="tech-card" style="margin-bottom: 20px;">
      <el-row :gutter="15" align="middle">
        <el-col :span="5">
          <el-input v-model="searchForm.keyword" placeholder="案件编号/保单号" clearable />
        </el-col>
        <el-col :span="4">
          <el-select v-model="searchForm.riskLevel" placeholder="风险等级" clearable>
            <el-option label="正常" :value="0" />
            <el-option label="低风险" :value="1" />
            <el-option label="中风险" :value="2" />
            <el-option label="高风险" :value="3" />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-select v-model="searchForm.status" placeholder="处理状态" clearable>
            <el-option label="待预测" value="pending" />
            <el-option label="已预测" value="predicted" />
            <el-option label="复核中" value="reviewing" />
            <el-option label="已通过" value="approved" />
            <el-option label="已拒赔" value="rejected" />
            <el-option label="已归档" value="archived" />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-button type="primary" @click="loadData"><el-icon><Search /></el-icon> 搜索</el-button>
          <el-button @click="resetSearch"><el-icon><Refresh /></el-icon> 重置</el-button>
        </el-col>
        <el-col :span="5" style="text-align: right;">
          <el-button type="primary" @click="showAddDialog = true"><el-icon><Plus /></el-icon> 录入案件</el-button>
          <el-button type="success" @click="showImportDialog = true"><el-icon><Upload /></el-icon> 批量导入</el-button>
        </el-col>
      </el-row>
    </div>

    <!-- 案件列表 -->
    <div class="tech-card">
      <el-table :data="caseList" style="width: 100%" v-loading="loading"
        header-cell-style="{ background: 'rgba(0,50,100,0.3)', color: '#e0e6ed' }">
        <el-table-column prop="caseId" label="案件编号" width="130" />
        <el-table-column prop="policyId" label="保单号" width="130" />
        <el-table-column prop="applicantName" label="投保人" width="100" />
        <el-table-column prop="claimAmount" label="理赔金额" width="110">
          <template #default="{ row }">
            ¥{{ row.claimAmount?.toLocaleString() }}
          </template>
        </el-table-column>
        <el-table-column prop="riskLevel" label="风险等级" width="100">
          <template #default="{ row }">
            <el-tag :type="riskTagType(row.riskLevel)" size="small">{{ riskLabel(row.riskLevel) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="录入时间" width="170" />
        <el-table-column label="操作" fixed="right" width="200">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="viewDetail(row)">详情</el-button>
            <el-button link type="primary" size="small" @click="predictSingle(row)">预测</el-button>
            <el-button link type="warning" size="small" v-if="row.status === 'reviewing'" @click="goReview(row)">复核</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        style="margin-top: 15px; justify-content: flex-end;"
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        @change="loadData"
      />
    </div>

    <!-- 录入案件对话框 -->
    <el-dialog v-model="showAddDialog" title="录入案件" width="650px">
      <el-form :model="caseForm" label-width="100px">
        <el-row :gutter="15">
          <el-col :span="12">
            <el-form-item label="投保人姓名">
              <el-input v-model="caseForm.applicantName" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="年龄">
              <el-input-number v-model="caseForm.age" :min="0" :max="120" style="width: 100%;" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="15">
          <el-col :span="12">
            <el-form-item label="保单号">
              <el-input v-model="caseForm.policyId" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="理赔金额">
              <el-input-number v-model="caseForm.claimAmount" :min="0" :step="100" style="width: 100%;" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="15">
          <el-col :span="12">
            <el-form-item label="病种">
              <el-input v-model="caseForm.disease" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="医院">
              <el-input v-model="caseForm.hospital" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="15">
          <el-col :span="12">
            <el-form-item label="住院天数">
              <el-input-number v-model="caseForm.hospitalDays" :min="0" style="width: 100%;" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="就诊日期">
              <el-date-picker v-model="caseForm.visitDate" type="date" value-format="YYYY-MM-DD" style="width: 100%;" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="submitCase">提交</el-button>
      </template>
    </el-dialog>

    <!-- 批量导入对话框 -->
    <el-dialog v-model="showImportDialog" title="批量导入案件" width="450px">
      <el-upload
        ref="uploadRef"
        drag
        action="/api/case/import"
        :headers="uploadHeaders"
        :on-success="onImportSuccess"
        :on-error="onImportError"
        accept=".xlsx,.xls"
      >
        <el-icon :size="40"><Upload /></el-icon>
        <div>将 Excel 文件拖到此处，或<em>点击上传</em></div>
        <template #tip>
          <div class="el-upload__tip">仅支持 .xlsx / .xls 文件</div>
        </template>
      </el-upload>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getCaseList, createCase, predictCase } from '../api'

const loading = ref(false)
const caseList = ref([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)

const searchForm = reactive({ keyword: '', riskLevel: '', status: '' })

const showAddDialog = ref(false)
const showImportDialog = ref(false)
const caseForm = reactive({
  applicantName: '', age: 30, policyId: '', claimAmount: 0,
  disease: '', hospital: '', hospitalDays: 0, visitDate: ''
})

const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${localStorage.getItem('token')}`
}))

const riskLabel = (v) => ['正常', '低风险', '中风险', '高风险'][v] || '未知'
const riskTagType = (v) => ['success', 'info', 'warning', 'danger'][v] || 'info'
const statusLabel = (v) => ({
  pending: '待预测', predicted: '已预测', reviewing: '复核中',
  approved: '已通过', rejected: '已拒赔', archived: '已归档'
}[v] || v)
const statusTagType = (v) => ({
  pending: 'info', predicted: '', reviewing: 'warning',
  approved: 'success', rejected: 'danger', archived: 'info'
}[v] || 'info')

const loadData = async () => {
  loading.value = true
  try {
    const res = await getCaseList({ page: page.value, pageSize: pageSize.value, ...searchForm })
    caseList.value = res.data.list
    total.value = res.data.total
  } catch {
    // 模拟数据
    caseList.value = [
      { caseId: 'CASE001', policyId: 'POL20240001', applicantName: '张三', claimAmount: 15000, riskLevel: 0, status: 'archived', createTime: '2024-06-01 10:00:00' },
      { caseId: 'CASE002', policyId: 'POL20240002', applicantName: '李四', claimAmount: 85000, riskLevel: 2, status: 'reviewing', createTime: '2024-06-02 14:30:00' },
      { caseId: 'CASE003', policyId: 'POL20240003', applicantName: '王五', claimAmount: 120000, riskLevel: 3, status: 'reviewing', createTime: '2024-06-03 09:15:00' }
    ]
    total.value = 3
  } finally {
    loading.value = false
  }
}

const resetSearch = () => {
  Object.assign(searchForm, { keyword: '', riskLevel: '', status: '' })
  page.value = 1
  loadData()
}

const submitCase = async () => {
  try {
    await createCase(caseForm)
    ElMessage.success('案件录入成功')
    showAddDialog.value = false
    loadData()
  } catch {}
}

const predictSingle = async (row) => {
  try {
    await predictCase(row.caseId)
    ElMessage.success('预测完成')
    loadData()
  } catch {}
}

const viewDetail = (row) => {
  ElMessage.info(`查看案件详情: ${row.caseId}`)
}

const goReview = (row) => {
  ElMessage.info(`进入复核: ${row.caseId}`)
}

const onImportSuccess = () => {
  ElMessage.success('导入成功')
  showImportDialog.value = false
  loadData()
}

const onImportError = () => {
  ElMessage.error('导入失败')
}

onMounted(() => loadData())
</script>

<style scoped>
.page-container { padding: 10px; }
.page-title { font-size: 20px; margin-bottom: 20px; }
</style>
