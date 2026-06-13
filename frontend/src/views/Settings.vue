<template>
  <div class="page-container">
    <h2 class="page-title glow-text">系统配置</h2>

    <el-row :gutter="20">
      <!-- 模型管理 -->
      <el-col :span="12">
        <div class="tech-card">
          <h3 class="card-title">模型管理</h3>
          <el-descriptions :column="1" border style="margin-top: 15px;">
            <el-descriptions-item label="当前模型">XGBoost v1.0</el-descriptions-item>
            <el-descriptions-item label="模型文件">xgb_model.pkl</el-descriptions-item>
            <el-descriptions-item label="标准化文件">scaler.pkl</el-descriptions-item>
            <el-descriptions-item label="更新时间">2024-06-01 10:00:00</el-descriptions-item>
          </el-descriptions>

          <el-upload
            action="/api/system/model/upload"
            :headers="uploadHeaders"
            :on-success="onModelUpload"
            accept=".pkl"
            style="margin-top: 15px;"
          >
            <el-button type="primary" size="small"><el-icon><Upload /></el-icon> 上传新模型</el-button>
          </el-upload>

          <h4 style="color: #8899aa; margin-top: 20px; margin-bottom: 10px;">历史版本</h4>
          <el-timeline>
            <el-timeline-item timestamp="2024-06-01" placement="top" color="#0096ff">
              <p>XGBoost v1.0 - 当前使用</p>
            </el-timeline-item>
            <el-timeline-item timestamp="2024-05-15" placement="top" color="#8899aa">
              <p>XGBoost v0.9 - 初始版本</p>
            </el-timeline-item>
          </el-timeline>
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
          <h3 class="card-title">系统日志</h3>
          <el-table :data="logs" style="width: 100%; margin-top: 10px;" max-height="250"
            header-cell-style="{ background: 'rgba(0,50,100,0.3)', color: '#e0e6ed' }">
            <el-table-column prop="time" label="时间" width="170" />
            <el-table-column prop="type" label="类型" width="100">
              <template #default="{ row }">
                <el-tag size="small" :type="row.type === 'error' ? 'danger' : ''">{{ row.type }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="content" label="内容" />
          </el-table>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getSystemConfig, updateSystemConfig } from '../api'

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

const logs = ref([
  { time: '2024-06-13 10:30:00', type: 'info', content: '用户 admin 登录系统' },
  { time: '2024-06-13 10:25:00', type: 'info', content: '案件 CASE003 预测完成' },
  { time: '2024-06-13 10:20:00', type: 'info', content: '批量导入 50 条案件数据' },
  { time: '2024-06-13 09:15:00', type: 'warning', content: 'AI接口响应超时，已重试' }
])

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
    ElMessage.success('配置已保存（模拟）')
  }
}

const onModelUpload = () => {
  ElMessage.success('模型上传成功')
}

onMounted(() => loadConfig())
</script>

<style scoped>
.page-container { padding: 10px; }
.page-title { font-size: 20px; margin-bottom: 20px; }
.card-title { font-size: 15px; color: #e0e6ed; margin-bottom: 15px; padding-left: 10px; border-left: 3px solid #0096ff; }
</style>
