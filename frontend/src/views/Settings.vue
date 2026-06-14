<template>
  <div class="page-container">
    <h2 class="page-title glow-text">系统配置</h2>

    <el-row :gutter="20">
      <!-- 模型管理 -->
      <el-col :span="12">
        <div class="tech-card">
          <h3 class="card-title">模型管理</h3>
          <el-descriptions :column="2" border style="margin-top: 15px;">
            <el-descriptions-item label="模型状态">
              <el-tag :type="modelInfo?.loaded ? 'success' : 'danger'" size="small">
                {{ modelInfo?.loaded ? '已加载' : '未加载' }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="模型名称">{{ modelInfo?.name || '-' }}</el-descriptions-item>
            <el-descriptions-item label="模型版本">{{ modelInfo?.version || '-' }}</el-descriptions-item>
            <el-descriptions-item label="特征数量">{{ modelInfo?.nFeatures || '-' }}</el-descriptions-item>
            <el-descriptions-item label="分类类别">{{ modelInfo?.nClasses || '-' }}</el-descriptions-item>
            <el-descriptions-item label="当前版本">{{ activeModel ? activeModel.version : '-' }}</el-descriptions-item>
            <el-descriptions-item label="更新时间" :span="2">{{ activeModel ? activeModel.createTime : '-' }}</el-descriptions-item>
          </el-descriptions>

          <!-- 特征重要性 -->
          <div v-if="featureImportance.length > 0" style="margin-top: 20px;">
            <h4 style="color: #8899aa; margin-bottom: 10px;">Top 10 特征重要性</h4>
            <div v-for="(item, index) in featureImportance.slice(0, 10)" :key="item.feature" style="display: flex; align-items: center; margin-bottom: 6px;">
              <span style="width: 130px; font-size: 12px; color: #e0e6ed; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">{{ item.feature }}</span>
              <div style="flex: 1; height: 16px; background: rgba(0,50,100,0.3); border-radius: 3px; margin: 0 10px; overflow: hidden;">
                <div :style="{ width: (item.importance * 100 / featureImportance[0].importance) + '%', height: '100%', background: 'linear-gradient(90deg, #0096ff, #00d4ff)', borderRadius: '3px' }"></div>
              </div>
              <span style="width: 50px; font-size: 12px; color: #00d4ff; text-align: right;">{{ (item.importance * 100).toFixed(1) }}%</span>
            </div>
          </div>

          <el-upload
            action="/api/system/model/upload"
            :headers="uploadHeaders"
            :on-success="onModelUpload"
            :on-error="onModelUploadError"
            accept=".pkl"
            style="margin-top: 15px;"
          >
            <el-button type="primary" size="small"><el-icon><Upload /></el-icon> 上传新模型</el-button>
          </el-upload>

          <h4 style="color: #8899aa; margin-top: 20px; margin-bottom: 10px;">历史版本</h4>
          <el-table :data="modelList" style="width: 100%" size="small"
            :header-cell-style="{ background: 'rgba(0,45,90,0.6)', color: '#e0e6ed' }">
            <el-table-column prop="version" label="版本" width="80" />
            <el-table-column prop="accuracy" label="准确率" width="80" />
            <el-table-column prop="createTime" label="创建时间" />
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
                  {{ row.status === 'active' ? '使用中' : '未使用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="80">
              <template #default="{ row }">
                <el-button v-if="row.status !== 'active'" link type="primary" size="small" @click="switchModel(row)">切换</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>

      <!-- 系统参数 -->
      <el-col :span="12">
        <div class="tech-card">
          <h3 class="card-title">系统参数配置</h3>
          <el-form :model="configForm" label-width="140px" style="margin-top: 15px;">
            <el-form-item label="低风险阈值">
              <el-slider v-model="configForm.lowThreshold" :max="1" :step="0.01" show-input />
            </el-form-item>
            <el-form-item label="中风险阈值">
              <el-slider v-model="configForm.midThreshold" :max="1" :step="0.01" show-input />
            </el-form-item>
            <el-form-item label="高风险阈值">
              <el-slider v-model="configForm.highThreshold" :max="1" :step="0.01" show-input />
            </el-form-item>
            <el-form-item label="文件上传大小限制(MB)">
              <el-input-number v-model="configForm.maxFileSize" :min="1" :max="100" />
            </el-form-item>
            <el-form-item label="预警欺诈率阈值(%)">
              <el-input-number v-model="configForm.alertFraudRate" :min="1" :max="100" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="saveConfig">保存配置</el-button>
              <el-button @click="loadConfig">重置</el-button>
            </el-form-item>
          </el-form>
        </div>

        <!-- 系统日志 -->
        <div class="tech-card" style="margin-top: 20px;">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
            <h3 class="card-title" style="margin-bottom: 0;">操作日志</h3>
            <el-button type="success" size="small" @click="exportLogs"><el-icon><Download /></el-icon> 导出日志</el-button>
          </div>
          <el-table :data="logs" style="width: 100%; margin-top: 10px;" max-height="250" v-loading="logLoading"
            :header-cell-style="{ background: 'rgba(0,45,90,0.6)', color: '#e0e6ed' }">
            <el-table-column prop="time" label="时间" width="170" />
            <el-table-column prop="user" label="用户" width="80" />
            <el-table-column prop="module" label="模块" width="80" />
            <el-table-column prop="action" label="操作" />
            <el-table-column prop="level" label="级别" width="70">
              <template #default="{ row }">
                <el-tag size="small" :type="row.level === 'error' ? 'danger' : row.level === 'warning' ? 'warning' : 'info'">{{ row.level }}</el-tag>
              </template>
            </el-table-column>
          </el-table>
          <el-pagination
            v-if="logTotal > 0"
            style="margin-top: 10px; justify-content: flex-end;"
            v-model:current-page="logPage"
            :page-size="20"
            :total="logTotal"
            layout="prev, pager, next"
            @change="loadLogs"
          />
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getSystemConfig, updateSystemConfig, getModelList, exportLogs as apiExportLogs, switchModelVersion, getLogs, getModelInfo, getFeatureImportance } from '../api'

const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${localStorage.getItem('token')}`
}))

const configForm = reactive({
  lowThreshold: 0.2,
  midThreshold: 0.5,
  highThreshold: 0.8,
  maxFileSize: 10,
  alertFraudRate: 20
})

const modelList = ref([])
const modelInfo = ref(null)
const featureImportance = ref([])
const logs = ref([])
const logLoading = ref(false)
const logPage = ref(1)
const logTotal = ref(0)

const activeModel = computed(() => modelList.value.find(m => m.status === 'active') || null)

const loadConfig = async () => {
  try {
    const res = await getSystemConfig()
    Object.assign(configForm, res.data)
  } catch {}
}

const saveConfig = async () => {
  try {
    await updateSystemConfig(configForm)
    ElMessage.success('配置已保存')
  } catch {
    ElMessage.error('配置保存失败')
  }
}

const loadModels = async () => {
  try {
    const res = await getModelList()
    modelList.value = res.data
  } catch {}
}

const loadModelInfo = async () => {
  try {
    const res = await getModelInfo()
    modelInfo.value = res.data
  } catch {}
}

const loadFeatureImportance = async () => {
  try {
    const res = await getFeatureImportance()
    featureImportance.value = res.data
  } catch {}
}

const switchModel = async (row) => {
  try {
    await switchModelVersion(row.id)
    ElMessage.success('模型切换成功')
    loadModels()
  } catch {
    ElMessage.error('模型切换失败')
  }
}

const loadLogs = async () => {
  logLoading.value = true
  try {
    const res = await getLogs({ page: logPage.value, pageSize: 20 })
    logs.value = res.data.list
    logTotal.value = res.data.total
  } catch {
    logs.value = []
    logTotal.value = 0
  } finally {
    logLoading.value = false
  }
}

const exportLogs = async () => {
  try {
    const res = await apiExportLogs()
    const url = window.URL.createObjectURL(new Blob([res]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'operation_logs.xlsx')
    document.body.appendChild(link)
    link.click()
    link.remove()
    ElMessage.success('日志导出成功')
  } catch {
    ElMessage.error('日志导出失败')
  }
}

const onModelUpload = (response) => {
  if (response.code === 200) {
    ElMessage.success('模型上传成功')
    loadModels()
  } else {
    ElMessage.error(response.message || '模型上传失败')
  }
}

const onModelUploadError = () => {
  ElMessage.error('模型上传失败')
}

let logTimer = null

onMounted(() => {
  loadConfig()
  loadModels()
  loadModelInfo()
  loadFeatureImportance()
  loadLogs()
  // 每3秒自动刷新日志
  logTimer = setInterval(loadLogs, 3000)
})

onUnmounted(() => {
  if (logTimer) clearInterval(logTimer)
})
</script>

<style scoped>
.page-container { padding: 10px; }
.page-title { font-size: 20px; margin-bottom: 20px; }
.card-title { font-size: 15px; color: #e0e6ed; margin-bottom: 15px; padding-left: 10px; border-left: 3px solid #0096ff; }
</style>
