<template>
  <div class="page-container">
    <h2 class="page-title glow-text">用户管理</h2>

    <div class="tech-card" style="margin-bottom: 20px;">
      <el-row :gutter="15" align="middle">
        <el-col :span="6">
          <el-input v-model="searchKeyword" placeholder="搜索用户名/姓名" clearable />
        </el-col>
        <el-col :span="4">
          <el-select v-model="searchRole" placeholder="角色" clearable>
            <el-option label="理赔审核员" value="reviewer" />
            <el-option label="风控管理员" value="admin" />
            <el-option label="系统管理员" value="superadmin" />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-button type="primary" @click="loadUsers"><el-icon><Search /></el-icon> 搜索</el-button>
          <el-button type="primary" @click="openAddDialog"><el-icon><Plus /></el-icon> 新增用户</el-button>
        </el-col>
      </el-row>
    </div>

    <div class="tech-card">
      <el-table :data="userList" style="width: 100%" v-loading="loading"
        header-cell-style="{ background: 'rgba(0,50,100,0.3)', color: '#e0e6ed' }">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="username" label="账号" width="120" />
        <el-table-column prop="realName" label="姓名" width="100" />
        <el-table-column prop="role" label="角色" width="120">
          <template #default="{ row }">
            <el-tag :type="roleTagType(row.role)" size="small">{{ roleLabel(row.role) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-switch v-model="row.status" :active-value="1" :inactive-value="0" @change="toggleStatus(row)" />
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="创建时间" width="170" />
        <el-table-column label="操作" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="editUser(row)">编辑</el-button>
            <el-button link type="danger" size="small" @click="deleteUser(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 新增/编辑用户对话框 -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑用户' : '新增用户'" width="450px">
      <el-form :model="userForm" label-width="80px">
        <el-form-item label="账号">
          <el-input v-model="userForm.username" :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="姓名">
          <el-input v-model="userForm.realName" />
        </el-form-item>
        <el-form-item label="密码" v-if="!isEdit">
          <el-input v-model="userForm.password" type="password" show-password />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="userForm.role" style="width: 100%;">
            <el-option label="理赔审核员" value="reviewer" />
            <el-option label="风控管理员" value="admin" />
            <el-option label="系统管理员" value="superadmin" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveUser">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getUserList, updateUser, deleteUser as apiDeleteUser, register } from '../api'

const loading = ref(false)
const searchKeyword = ref('')
const searchRole = ref('')
const userList = ref([])

const dialogVisible = ref(false)
const isEdit = ref(false)
const userForm = reactive({ id: null, username: '', realName: '', password: '', role: 'reviewer' })

const roleLabel = (v) => ({ reviewer: '理赔审核员', admin: '风控管理员', superadmin: '系统管理员' }[v] || v)
const roleTagType = (v) => ({ reviewer: '', admin: 'warning', superadmin: 'danger' }[v] || 'info')

const loadUsers = async () => {
  loading.value = true
  try {
    const res = await getUserList({ keyword: searchKeyword.value, role: searchRole.value })
    userList.value = res.data
  } catch {
    userList.value = [
      { id: 1, username: 'admin', realName: '系统管理员', role: 'superadmin', status: 1, createTime: '2024-01-01 00:00:00' },
      { id: 2, username: 'reviewer1', realName: '张三', role: 'reviewer', status: 1, createTime: '2024-03-15 10:00:00' },
      { id: 3, username: 'admin2', realName: '李四', role: 'admin', status: 1, createTime: '2024-04-01 09:00:00' }
    ]
  } finally {
    loading.value = false
  }
}

const openAddDialog = () => {
  isEdit.value = false
  Object.assign(userForm, { id: null, username: '', realName: '', password: '', role: 'reviewer' })
  dialogVisible.value = true
}

const editUser = (row) => {
  isEdit.value = true
  Object.assign(userForm, { ...row })
  dialogVisible.value = true
}

const saveUser = async () => {
  try {
    if (isEdit.value) {
      await updateUser(userForm)
    } else {
      await register(userForm)
    }
    ElMessage.success('保存成功')
    dialogVisible.value = false
    loadUsers()
  } catch {}
}

const deleteUser = async (row) => {
  await ElMessageBox.confirm(`确认删除用户 ${row.username}？`, '提示', { type: 'warning' })
  try {
    await apiDeleteUser(row.id)
    ElMessage.success('删除成功')
    loadUsers()
  } catch {}
}

const toggleStatus = async (row) => {
  try {
    await updateUser({ id: row.id, status: row.status })
    ElMessage.success('状态更新成功')
  } catch {}
}

onMounted(() => loadUsers())
</script>

<style scoped>
.page-container { padding: 10px; }
.page-title { font-size: 20px; margin-bottom: 20px; }
</style>
