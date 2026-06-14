<template>
  <div class="page-container">
    <h2 class="page-title glow-text">案件管理</h2>

    <!-- 操作栏 -->
    <div class="tech-card" style="margin-bottom: 20px;">
      <!-- 搜索区 -->
      <el-row :gutter="10" align="middle" style="margin-bottom: 12px;">
        <el-col :span="5">
          <el-input v-model="searchForm.keyword" placeholder="案件编号/保单号" clearable />
        </el-col>
        <el-col :span="4">
          <el-select v-model="searchForm.riskLevel" placeholder="风险等级" clearable style="width:100%">
            <el-option label="正常" :value="0" />
            <el-option label="低风险" :value="1" />
            <el-option label="中风险" :value="2" />
            <el-option label="高风险" :value="3" />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-select v-model="searchForm.status" placeholder="处理状态" clearable style="width:100%">
            <el-option label="待预测" value="pending" />
            <el-option label="待复核" value="reviewing" />
            <el-option label="已复核" value="reviewed" />
            <el-option label="已通过" value="approved" />
            <el-option label="已拒赔" value="rejected" />
            <el-option label="已归档" value="archived" />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-select v-model="searchForm.sourceFile" placeholder="数据来源" clearable style="width:100%">
            <el-option v-for="s in sourceList" :key="s" :label="s" :value="s" />
          </el-select>
        </el-col>
        <el-col :span="7" style="text-align: right;">
          <el-button type="primary" @click="loadData"><el-icon><Search /></el-icon> 搜索</el-button>
          <el-button @click="resetSearch"><el-icon><Refresh /></el-icon> 重置</el-button>
        </el-col>
      </el-row>
      <!-- 按钮区 -->
      <el-row align="middle" justify="end">
        <el-col :span="24" style="display: flex; justify-content: flex-end; gap: 8px; flex-wrap: wrap;">
          <el-button type="primary" @click="showAddDialog = true"><el-icon><Plus /></el-icon> 录入案件</el-button>
          <el-button type="success" @click="showImportDialog = true"><el-icon><Upload /></el-icon> 批量导入</el-button>
          <el-dropdown @command="handleBatchCommand" :disabled="!selectedRows.length && !selectAllMode">
            <el-button type="warning" plain>
              批量操作 {{ selectAllMode ? `(全部 ${total})` : (selectedRows.length > 0 ? `(${selectedRows.length})` : '') }}<el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="predict"><el-icon><Cpu /></el-icon> 批量预测</el-dropdown-item>
                <el-dropdown-item command="approve"><el-icon><Check /></el-icon> 批量通过</el-dropdown-item>
                <el-dropdown-item command="reject"><el-icon><Close /></el-icon> 批量拒赔</el-dropdown-item>
                <el-dropdown-item command="archive"><el-icon><Folder /></el-icon> 批量归档</el-dropdown-item>
                <el-dropdown-item command="reset"><el-icon><RefreshLeft /></el-icon> 重置状态</el-dropdown-item>
                <el-dropdown-item command="delete" divided><el-icon><Delete /></el-icon> 批量删除</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <el-button v-if="!selectAllMode" plain @click="toggleSelectAll" style="border-color: #409eff; color: #409eff;">全选</el-button>
          <el-button v-else plain @click="cancelSelectAll" style="border-color: #f56c6c; color: #f56c6c;">取消全选</el-button>
          <el-button plain @click="downloadTemplate"><el-icon><Download /></el-icon> 模板</el-button>
          <el-button type="warning" plain @click="handleExport"><el-icon><Download /></el-icon> 导出</el-button>
        </el-col>
      </el-row>
    </div>

    <!-- 案件列表 -->
    <div class="tech-card">
      <el-table :data="caseList" style="width: 100%" v-loading="loading"
        :header-cell-style="{ background: 'rgba(0,45,90,0.6)', color: '#e0e6ed' }"
        @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="50" fixed="left" />
        
        <!-- 动态列：根据实际数据生成 -->
        <el-table-column 
          v-for="col in dynamicColumns" 
          :key="col.prop"
          :prop="col.prop"
          :label="col.label"
          :width="col.width"
          :show-overflow-tooltip="col.showOverflow"
        >
          <template #header>
            <el-tooltip :content="col.title" placement="top">
              <span>{{ col.label }}</span>
            </el-tooltip>
          </template>
          <template #default="{ row }" v-if="col.formatter">
            {{ col.formatter(row[col.prop]) }}
          </template>
        </el-table-column>

        <el-table-column label="操作" fixed="right" width="220">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="viewDetail(row)">详情</el-button>
            <el-button link type="primary" size="small" v-if="row.status === 'pending'" @click="predictSingle(row)">预测</el-button>
            <el-button link type="warning" size="small" v-if="row.status === 'reviewing'" @click="goReview(row)">去复核</el-button>
            <el-button link type="warning" size="small" v-if="row.status === 'approved' || row.status === 'reviewed'" @click="reReview(row)">重新复核</el-button>
            <el-button link type="danger" size="small" @click="handleDelete(row)">删除</el-button>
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
              <el-input v-model="caseForm.mbrFirstName" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="年龄">
              <el-input-number v-model="caseForm.noOfYr" :min="0" :max="120" style="width: 100%;" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="15">
          <el-col :span="12">
            <el-form-item label="保单号">
              <el-input v-model="caseForm.clNo" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="申请金额">
              <el-input-number v-model="caseForm.appAmt" :min="0" :step="100" style="width: 100%;" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="15">
          <el-col :span="12">
            <el-form-item label="诊断描述">
              <el-input v-model="caseForm.diagDesc" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="医院名称">
              <el-input v-model="caseForm.provName" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="15">
          <el-col :span="12">
            <el-form-item label="共付比例(%)">
              <el-input-number v-model="caseForm.copayPct" :min="0" :max="100" style="width: 100%;" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="免赔额">
              <el-input-number v-model="caseForm.dedAmt" :min="0" style="width: 100%;" />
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
        name="file"
      >
        <el-icon :size="40"><Upload /></el-icon>
        <div>将 Excel 文件拖到此处，或<em>点击上传</em></div>
        <template #tip>
          <div class="el-upload__tip">仅支持 .xlsx / .xls 文件</div>
        </template>
      </el-upload>
    </el-dialog>

    <!-- 案件详情对话框 -->
    <el-dialog v-model="showDetailDialog" title="案件详情" width="750px" class="dark-dialog">
      <el-descriptions :column="2" border v-if="detailData">
        <el-descriptions-item label="案件编号">{{ detailData.caseId }}</el-descriptions-item>
        <el-descriptions-item label="保单号">{{ detailData.clNo }}</el-descriptions-item>
        <el-descriptions-item label="诊断描述">{{ detailData.diagDesc || '-' }}</el-descriptions-item>
        <el-descriptions-item label="医院名称">{{ detailData.provName || '-' }}</el-descriptions-item>
        <el-descriptions-item label="申请金额">¥{{ Number(detailData.appAmt || 0).toLocaleString() }}</el-descriptions-item>
        <el-descriptions-item label="赔付金额(USD)">¥{{ Number(detailData.payAmtUsd || 0).toLocaleString() }}</el-descriptions-item>
        <el-descriptions-item label="共付比例">{{ detailData.copayPct || 0 }}%</el-descriptions-item>
        <el-descriptions-item label="免赔额">{{ detailData.dedAmt || 0 }}</el-descriptions-item>
        <el-descriptions-item label="风险等级">
          <el-tag :type="riskTagType(detailData.riskLevel)" size="small">{{ riskLabel(detailData.riskLevel) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="statusTagType(detailData.status)" size="small">{{ statusLabel(detailData.status) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="录入时间">{{ detailData.createTime }}</el-descriptions-item>
        <el-descriptions-item label="录入人">{{ detailData.creator || '-' }}</el-descriptions-item>
        <el-descriptions-item label="数据来源">{{ detailData.sourceFile || '-' }}</el-descriptions-item>
      </el-descriptions>

      <!-- 状态流转 -->
      <div style="margin-top: 20px;" v-if="detailData">
        <h4 style="color: #00d4ff; margin-bottom: 10px;">处理进度</h4>
        <el-steps :active="statusStep" finish-status="success" align-center>
          <el-step title="待预测" />
          <el-step title="已预测" />
          <el-step title="复核中" />
          <el-step title="已完成" />
        </el-steps>
      </div>

      <!-- 预测结果 -->
      <div v-if="detailData?.riskResult" style="margin-top: 20px;">
        <h4 style="color: #00d4ff; margin-bottom: 10px;">预测结果</h4>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="欺诈概率">{{ (detailData.riskResult.probability * 100).toFixed(1) }}%</el-descriptions-item>
          <el-descriptions-item label="模型版本">{{ detailData.riskResult.modelVersion }}</el-descriptions-item>
          <el-descriptions-item label="预测耗时">{{ detailData.riskResult.predictTime }}ms</el-descriptions-item>
          <el-descriptions-item label="预测时间">{{ detailData.riskResult.createTime }}</el-descriptions-item>
        </el-descriptions>
      </div>

      <!-- 复核记录 -->
      <div v-if="detailData?.riskResult?.reviewComment" style="margin-top: 20px;">
        <h4 style="color: #00d4ff; margin-bottom: 10px;">复核记录</h4>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="审核结果">
            <el-tag :type="detailData.riskResult.reviewResult === 'approved' ? 'success' : 'danger'" size="small">
              {{ detailData.riskResult.reviewResult === 'approved' ? '审核通过' : '拒赔' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="审核人">{{ detailData.riskResult.reviewer || '-' }}</el-descriptions-item>
          <el-descriptions-item label="复核意见" :span="2">{{ detailData.riskResult.reviewComment }}</el-descriptions-item>
          <el-descriptions-item label="审核时间" :span="2">{{ detailData.riskResult.reviewTime || '-' }}</el-descriptions-item>
        </el-descriptions>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getCaseList, getCaseSources, createCase, predictCase, deleteCase, getCaseDetail, exportCases, batchDeleteCases, batchUpdateStatus, addToReview } from '../api'
import { useRouter } from 'vue-router'
import { ArrowDown, Cpu, Check, Close, Folder, RefreshLeft, Delete } from '@element-plus/icons-vue'

const router = useRouter()

const loading = ref(false)
const caseList = ref([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const selectedRows = ref([])
const selectAllMode = ref(false)

const searchForm = reactive({ keyword: '', riskLevel: '', status: '', sourceFile: '' })
const sourceList = ref([])

watch(() => searchForm.sourceFile, (newVal) => {
  if (newVal) {
    page.value = 1
    loadData()
  } else {
    caseList.value = []
    total.value = 0
  }
})

watch(() => searchForm.riskLevel, () => {
  if (searchForm.sourceFile) {
    page.value = 1
    loadData()
  }
})

watch(() => searchForm.status, () => {
  if (searchForm.sourceFile) {
    page.value = 1
    loadData()
  }
})

const showAddDialog = ref(false)
const showImportDialog = ref(false)
const showDetailDialog = ref(false)
const detailData = ref(null)

const caseForm = reactive({
  mbrFirstName: '', noOfYr: 30, clNo: '', appAmt: 0,
  diagDesc: '', provName: '', copayPct: 0, dedAmt: 0
})

const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${localStorage.getItem('token')}`
}))

const riskLabel = (v) => ['正常', '低风险', '中风险', '高风险'][v] || '未知'
const riskTagType = (v) => ['success', 'info', 'warning', 'danger'][v] || 'info'
const statusLabel = (v) => ({
  pending: '待预测', reviewing: '待复核', reviewed: '已复核',
  approved: '已通过', rejected: '已拒赔', archived: '已归档'
}[v] || v)
const statusTagType = (v) => ({
  pending: 'info', reviewing: 'warning', reviewed: 'success',
  approved: 'success', rejected: 'danger', archived: 'info'
}[v] || 'info')

// 字段名 -> 中文标签（表头只显示中文，英文放 tooltip）
const fieldLabels = {
  caseId: '案件编号', clNo: '保单号', lineNo: '行号',
  incurDateFrom: '发生日期起', incurDateTo: '发生日期止',
  benHead: '受益人', diagCode: '诊断代码', diagDesc: '诊断描述',
  scmaOidClLineStatus: '状态', orgPresAmt: '原始处方金额',
  orgPresAmtValue: '原始处方金额值', appAmt: '申请金额',
  benSpend: '受益人花费', provCode: '机构代码', provName: '机构名称',
  payDate: '支付日期', payAmt: '支付金额', payAmtUsd: '赔付金额(USD)',
  mbrNo: '会员编号', subAmt: '自付金额', clSocialPayAmt: '社保支付',
  clOwnerPayAmt: '业主支付', clSelfCatPayAmt: '自费类别',
  totalReceiptAmt: '总收据金额', copayPct: '共付比例%',
  dedAmt: '免赔额', noOfYr: '年龄', provLevel: '机构等级',
  mbrType: '会员类型', mbrFirstName: '会员姓名',
  payeeFirstName: '收款人姓名', insurInvoiceInd: '保险发票标识',
  orgInsurInvoiceInd: '原始保险发票标识', invoiceCnt: '发票数量',
  fxRate: '汇率', clLineNo: '理赔行号', pocyPlanDesc: '计划描述',
  status: '状态', creator: '录入人', createTime: '录入时间',
  riskLevel: '风险等级', probability: '欺诈概率',
}

// 字段英文名（用于 tooltip）
const fieldEnglish = {
  caseId: 'Case ID', clNo: 'CL_NO', lineNo: 'LINE_NO',
  incurDateFrom: 'INCUR_DATE_FROM', incurDateTo: 'INCUR_DATE_TO',
  benHead: 'BEN_HEAD', diagCode: 'DIAG_CODE', diagDesc: 'DIAG_DESC',
  scmaOidClLineStatus: 'SCMA_OID_CL_LINE_STATUS', orgPresAmt: 'ORG_PRES_AMT',
  orgPresAmtValue: 'ORG_PRES_AMT_VALUE', appAmt: 'APP_AMT',
  benSpend: 'BEN_SPEND', provCode: 'PROV_CODE', provName: 'PROV_NAME',
  payDate: 'PAY_DATE', payAmt: 'PAY_AMT', payAmtUsd: 'PAY_AMT_USD',
  mbrNo: 'MBR_NO', subAmt: 'SUB_AMT', clSocialPayAmt: 'CL_SOCIAL_PAY_AMT',
  clOwnerPayAmt: 'CL_OWNER_PAY_AMT', clSelfCatPayAmt: 'CL_SELF_CAT_PAY_AMT',
  totalReceiptAmt: 'TOTAL_RECEIPT_AMT', copayPct: 'COPAY_PCT',
  dedAmt: 'DED_AMT', noOfYr: 'NO_OF_YR', provLevel: 'PROV_LEVEL',
  mbrType: 'MBR_TYPE', mbrFirstName: 'MBR_FIRST_NAME',
  payeeFirstName: 'PAYEE_FIRST_NAME', insurInvoiceInd: 'INSUR_INVOICE_IND',
  orgInsurInvoiceInd: 'ORG_INSUR_INVOICE_IND', invoiceCnt: 'INVOICE_CNT',
  fxRate: 'FX_RATE', clLineNo: 'CL_LINE_NO', pocyPlanDesc: 'POCY_PLAN_DESC',
  status: 'Status', creator: 'Creator', createTime: 'Create Time',
  riskLevel: 'Risk Level', probability: 'Probability',
}

// 动态列配置
const dynamicColumns = computed(() => {
  if (!caseList.value.length) return []
  
  // 获取第一条数据的所有字段
  const firstRow = caseList.value[0]
  const allKeys = Object.keys(firstRow)
  
  // 排除内部字段和操作字段
  const excludeKeys = ['id', 'riskResult']
  
  return allKeys
    .filter(key => !excludeKeys.includes(key))
    .map(key => {
      const label = fieldLabels[key] || key
      const english = fieldEnglish[key] || key
      const isMoney = ['appAmt', 'payAmtUsd', 'benSpend', 'subAmt', 
                       'clSocialPayAmt', 'clOwnerPayAmt', 'clSelfCatPayAmt',
                       'totalReceiptAmt', 'dedAmt', 'orgPresAmtValue'].includes(key)
      const isPercent = key === 'copayPct'
      const isRiskLevel = key === 'riskLevel'
      const isStatus = key === 'status'
      
      let formatter = null
      if (isMoney) {
        formatter = (val) => val ? `¥${Number(val).toLocaleString()}` : '¥0'
      } else if (isPercent) {
        formatter = (val) => val ? `${val}%` : '0%'
      } else if (isRiskLevel) {
        formatter = (val) => riskLabel(val)
      } else if (isStatus) {
        formatter = (val) => statusLabel(val)
      }
      
      return {
        prop: key,
        label,
        title: `${label}\n${english}`,  // tooltip 显示中英文
        width: isMoney || isPercent ? 110 : (key === 'caseId' || key === 'clNo' ? 120 : undefined),
        showOverflow: !isMoney && !isPercent && !isRiskLevel && !isStatus,
        formatter,
      }
    })
})

const statusStep = computed(() => {
  if (!detailData.value) return 0
  const s = detailData.value.status
  if (s === 'pending') return 0
  if (s === 'predicted') return 1
  if (s === 'reviewing') return 2
  return 3
})

const handleSelectionChange = (rows) => {
  selectedRows.value = rows
}

const loadData = async () => {
  loading.value = true
  clearSelectAll()
  try {
    // 未选择数据来源时不加载数据
    if (!searchForm.sourceFile) {
      caseList.value = []
      total.value = 0
      loading.value = false
      return
    }
    const res = await getCaseList({ page: page.value, pageSize: pageSize.value, ...searchForm })
    if (res?.data?.list) {
      caseList.value = res.data.list
    } else {
      caseList.value = []
    }
    total.value = res?.data?.total || 0
  } catch (err) {
    console.error('loadData error:', err)
    caseList.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const loadSources = async () => {
  try {
    const res = await getCaseSources()
    sourceList.value = res.data || []
  } catch {}
}

const resetSearch = () => {
  Object.assign(searchForm, { keyword: '', riskLevel: '', status: '', sourceFile: '' })
  page.value = 1
  clearSelectAll()
  loadData()
}

const submitCase = async () => {
  try {
    const res = await createCase(caseForm)
    ElMessage.success('案件录入成功')
    // 显示数据校验警告
    if (res.data?.warnings && res.data.warnings.length > 0) {
      ElMessageBox.alert(res.data.warnings.join('\n'), '数据校验提醒', { type: 'warning' })
    }
    showAddDialog.value = false
    loadData()
  } catch {
    ElMessage.error('案件录入失败')
  }
}

const predictSingle = async (row) => {
  try {
    await predictCase(row.caseId)
    ElMessage.success('预测完成')
    loadData()
  } catch {
    ElMessage.error('预测失败')
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(`确定删除案件 ${row.caseId} 吗？`, '确认删除', {
      type: 'warning'
    })
    await deleteCase(row.caseId)
    ElMessage.success('删除成功')
    loadData()
  } catch {
    // 用户取消删除
  }
}

const handleExport = async () => {
  try {
    const ids = selectedRows.value.map(r => r.caseId).join(',')
    const res = await exportCases(ids ? { ids } : {})
    const url = window.URL.createObjectURL(new Blob([res]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'cases_export.xlsx')
    document.body.appendChild(link)
    link.click()
    link.remove()
    ElMessage.success('导出成功')
  } catch {
    ElMessage.error('导出失败')
  }
}

const viewDetail = async (row) => {
  try {
    const res = await getCaseDetail(row.caseId)
    detailData.value = res.data
  } catch {
    detailData.value = row
    ElMessage.warning('获取详情失败，显示基本信息')
  }
  showDetailDialog.value = true
}

const goReview = async (row) => {
  try {
    const res = await addToReview(row.caseId)
    if (res.code === 200) {
      ElMessage.success('已添加到复核队列')
      loadData()
    }
  } catch (e) {
    // 错误已在拦截器中处理
  }
}

const reReview = async (row) => {
  try {
    const res = await addToReview(row.caseId)
    if (res.code === 200) {
      ElMessage.success('已重新添加到复核队列')
      loadData()
    }
  } catch (e) {
    // 错误已在拦截器中处理
  }
}

const downloadTemplate = () => {
  // 生成一个包含所有字段名的空 Excel 模板
  const headers = [
    'APP_AMT', 'SUB_AMT', 'BEN_SPEND', 'CL_SOCIAL_PAY_AMT', 'TOTAL_RECEIPT_AMT',
    'PAY_AMT_USD', 'COPAY_PCT', 'ORG_PRES_AMT_VALUE', 'NO_OF_YR', 'CL_OWNER_PAY_AMT',
    'CL_SELF_CAT_PAY_AMT', 'DED_AMT', 'CL_LINE_NO', 'FX_RATE', 'INVOICE_CNT',
    'PROV_CODE', 'PROV_LEVEL', 'MBR_TYPE', 'MBR_FIRST_NAME', 'INSUR_INVOICE_IND',
    'ORG_INSUR_INVOICE_IND', 'PAYEE_FIRST_NAME', 'CL_NO', 'DIAG_CODE', 'DIAG_DESC',
    'PROV_NAME', 'POCY_PLAN_DESC',
  ]
  // 用 CSV 方式下载
  const csv = '\uFEFF' + headers.join(',') + '\n'
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' })
  const url = window.URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', '案件导入模板.csv')
  document.body.appendChild(link)
  link.click()
  link.remove()
  ElMessage.success('模板下载成功')
}

const onImportSuccess = (res) => {
  let data = res
  if (typeof res === 'string') {
    try { data = JSON.parse(res) } catch { data = { message: res } }
  }
  if (data.code === 200) {
    ElMessage.success(data.message || '导入成功')
    if (data.data?.warnings?.length > 0) {
      ElMessageBox.alert(data.data.warnings.join('\n'), '数据校验提醒', { type: 'warning' })
    }
    showImportDialog.value = false
    // 自动切换到导入的数据来源并刷新
    if (data.data?.sourceFile) {
      searchForm.sourceFile = data.data.sourceFile
      loadSources()
    }
    page.value = 1
    loadData()
  } else {
    ElMessage.error(data.message || '导入失败')
  }
}

const onImportError = (err) => {
  console.error('import error:', err)
  ElMessage.error('导入失败，请检查文件格式')
}

// ========== 批量操作 ==========
const getSelectedIds = () => {
  if (selectAllMode.value) return allCaseIds.value
  return selectedRows.value.map(r => r.caseId)
}

const allCaseIds = ref([])

const toggleSelectAll = async () => {
  try {
    const res = await getCaseList({ page: 1, pageSize: 10000, ...searchForm })
    allCaseIds.value = res.data.list.map(c => c.caseId)
    selectAllMode.value = true
    ElMessage.success(`已全选 ${allCaseIds.value.length} 条案件`)
  } catch {
    ElMessage.error('全选失败')
  }
}

const cancelSelectAll = () => {
  selectAllMode.value = false
  allCaseIds.value = []
}

// 搜索/翻页时取消全选
const clearSelectAll = () => {
  if (selectAllMode.value) cancelSelectAll()
}

const handleBatchCommand = (command) => {
  const handlers = {
    predict: batchPredictSelected,
    approve: batchApprove,
    reject: batchReject,
    archive: batchArchive,
    reset: batchReset,
    delete: batchDelete,
  }
  handlers[command]?.()
}

const batchPredictSelected = async () => {
  const ids = getSelectedIds()
  if (!ids.length) return ElMessage.warning('请先选择案件')
  try {
    await ElMessageBox.confirm(`确定对选中的 ${ids.length} 条案件进行预测吗？`, '批量预测', { type: 'info' })
    // 逐条预测
    let success = 0, fail = 0
    for (const id of ids) {
      try {
        await predictCase(id)
        success++
      } catch { fail++ }
    }
    ElMessage.success(`预测完成：成功 ${success} 条，失败 ${fail} 条`)
    loadData()
  } catch { /* 用户取消 */ }
}

const batchApprove = async () => {
  const ids = getSelectedIds()
  if (!ids.length) return ElMessage.warning('请先选择案件')
  try {
    await ElMessageBox.confirm(`确定通过选中的 ${ids.length} 条案件吗？`, '批量通过', { type: 'success' })
    const res = await batchUpdateStatus(ids, 'approved', 'approved')
    ElMessage.success(res.message || '批量通过完成')
    loadData()
  } catch { /* 用户取消 */ }
}

const batchReject = async () => {
  const ids = getSelectedIds()
  if (!ids.length) return ElMessage.warning('请先选择案件')
  try {
    await ElMessageBox.confirm(`确定拒赔选中的 ${ids.length} 条案件吗？`, '批量拒赔', { type: 'warning' })
    const res = await batchUpdateStatus(ids, 'rejected', 'rejected')
    ElMessage.success(res.message || '批量拒赔完成')
    loadData()
  } catch { /* 用户取消 */ }
}

const batchArchive = async () => {
  const ids = getSelectedIds()
  if (!ids.length) return ElMessage.warning('请先选择案件')
  try {
    await ElMessageBox.confirm(`确定归档选中的 ${ids.length} 条案件吗？`, '批量归档', { type: 'info' })
    const res = await batchUpdateStatus(ids, 'archived', '')
    ElMessage.success(res.message || '批量归档完成')
    loadData()
  } catch { /* 用户取消 */ }
}

const batchReset = async () => {
  const ids = getSelectedIds()
  if (!ids.length) return ElMessage.warning('请先选择案件')
  try {
    await ElMessageBox.confirm(`确定将选中的 ${ids.length} 条案件重置为待预测状态吗？`, '重置状态', { type: 'info' })
    const res = await batchUpdateStatus(ids, 'pending', '')
    ElMessage.success(res.message || '状态重置完成')
    loadData()
  } catch { /* 用户取消 */ }
}

const batchDelete = async () => {
  const ids = getSelectedIds()
  if (!ids.length) return ElMessage.warning('请先选择案件')
  try {
    await ElMessageBox.confirm(`确定删除选中的 ${ids.length} 条案件吗？此操作不可恢复！`, '批量删除', {
      type: 'warning',
      confirmButtonText: '确定删除',
      cancelButtonText: '取消'
    })
    const res = await batchDeleteCases(ids)
    ElMessage.success(res.message || '批量删除完成')
    selectedRows.value = []
    loadData()
  } catch { /* 用户取消 */ }
}

onMounted(() => { loadSources() })
</script>

<style scoped>
.page-container { padding: 10px; }
.page-title { font-size: 20px; margin-bottom: 20px; }

:deep(.dark-dialog .el-dialog) {
  background: linear-gradient(145deg, #0b1e38 0%, #071428 100%) !important;
  border: 1px solid rgba(0, 150, 255, 0.25) !important;
  border-radius: 12px !important;
  box-shadow: 0 8px 40px rgba(0, 0, 0, 0.6), 0 0 30px rgba(0, 100, 200, 0.1) !important;
}
:deep(.dark-dialog .el-dialog__header) {
  background: rgba(0, 40, 80, 0.25) !important;
  border-bottom: 1px solid rgba(0, 150, 255, 0.15) !important;
}
:deep(.dark-dialog .el-dialog__title) {
  color: #e0e6ed !important;
  font-weight: 600;
}
:deep(.dark-dialog .el-dialog__headerbtn .el-dialog__close) {
  color: #8899aa !important;
}
:deep(.dark-dialog .el-dialog__headerbtn:hover .el-dialog__close) {
  color: #00d4ff !important;
}
:deep(.dark-dialog .el-descriptions__label) {
  background: rgba(0, 45, 90, 0.45) !important;
}
:deep(.dark-dialog .el-descriptions__content) {
  color: #e0e6ed !important;
  background: rgba(6, 18, 38, 0.6) !important;
}
:deep(.dark-dialog .el-descriptions__cell) {
  border-color: rgba(0, 150, 255, 0.12) !important;
}
:deep(.dark-dialog .el-descriptions__header .el-descriptions__title) {
  color: #e0e6ed !important;
}
:deep(.dark-dialog .el-step__line) {
  background-color: rgba(136, 153, 170, 0.3) !important;
}
</style>
