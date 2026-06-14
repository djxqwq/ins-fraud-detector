<template>
  <el-container class="layout-container">
    <!-- 侧边栏 -->
    <el-aside :width="isCollapse ? '64px' : '220px'" class="sidebar">
      <div class="logo">
        <img src="/logo.png" alt="logo" class="logo-img" />
        <span v-show="!isCollapse" class="logo-text">智能风控</span>
      </div>

      <el-menu
        :default-active="currentRoute"
        :collapse="isCollapse"
        router
        class="sidebar-menu"
        background-color="transparent"
        text-color="#8899aa"
        active-text-color="#00d4ff"
      >
        <el-menu-item v-for="item in visibleMenuItems" :key="item.path" :index="item.path">
          <el-icon><component :is="item.icon" /></el-icon>
          <template #title>{{ item.title }}</template>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <!-- 顶部栏 -->
      <el-header class="header">
        <div class="header-left">
          <el-icon class="collapse-btn" @click="isCollapse = !isCollapse">
            <Fold v-if="!isCollapse" />
            <Expand v-else />
          </el-icon>
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item>{{ currentTitle }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>

        <div class="header-right">
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              <el-avatar :size="32" style="background: linear-gradient(135deg, #0096ff, #00d4ff); font-size: 14px; font-weight: bold;">
                {{ avatarLetter }}
              </el-avatar>
              <span class="username">{{ userStore.userInfo.realName || userStore.userInfo.username || '用户' }}</span>
              <el-tag size="small" style="margin-left: 5px;" :type="roleTagType">{{ roleLabel }}</el-tag>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <!-- 主内容区 -->
      <el-main class="main-content">
        <router-view v-slot="{ Component }">
          <keep-alive>
            <component :is="Component" />
          </keep-alive>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Fold, Expand, ArrowDown } from '@element-plus/icons-vue'
import { useUserStore } from '../store/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const isCollapse = ref(false)

const allMenuItems = [
  { path: '/dashboard', title: '风控数据大屏', icon: 'DataAnalysis', roles: ['reviewer', 'admin', 'superadmin'] },
  { path: '/cases', title: '案件管理', icon: 'Document', roles: ['reviewer', 'admin', 'superadmin'] },
  { path: '/predict', title: '智能风控预测', icon: 'MagicStick', roles: ['reviewer', 'admin', 'superadmin'] },
  { path: '/review', title: '人工审核审批', icon: 'Checked', roles: ['reviewer', 'admin', 'superadmin'] },
  { path: '/visualization', title: '数据可视化', icon: 'TrendCharts', roles: ['admin', 'superadmin'] },
  { path: '/users', title: '用户管理', icon: 'User', roles: ['superadmin'] },
  { path: '/settings', title: '系统配置', icon: 'Setting', roles: ['superadmin'] }
]

const visibleMenuItems = computed(() => {
  const role = userStore.userInfo?.role || 'reviewer'
  return allMenuItems.filter(item => item.roles.includes(role))
})

const currentRoute = computed(() => route.path)
const currentTitle = computed(() => {
  const item = allMenuItems.find(m => m.path === route.path)
  return item ? item.title : ''
})

const roleLabel = computed(() => {
  const role = userStore.userInfo?.role || ''
  return { reviewer: '审核员', admin: '风控管理员', superadmin: '系统管理员' }[role] || role
})

const roleTagType = computed(() => {
  const role = userStore.userInfo?.role || ''
  return { reviewer: '', admin: 'warning', superadmin: 'danger' }[role] || 'info'
})

const avatarLetter = computed(() => {
  const name = userStore.userInfo?.realName || userStore.userInfo?.username || '用'
  return name.charAt(0).toUpperCase()
})

const handleCommand = (command) => {
  if (command === 'logout') {
    userStore.logout()
    router.push('/login')
  }
}
</script>

<style scoped>
.layout-container {
  height: 100vh;
  background: #0a1628;
}

.sidebar {
  background: linear-gradient(180deg, rgba(5, 15, 35, 0.98) 0%, rgba(10, 25, 50, 0.98) 100%);
  border-right: 1px solid rgba(0, 150, 255, 0.15);
  transition: width 0.3s;
  overflow: hidden;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  border-bottom: 1px solid rgba(0, 150, 255, 0.15);
}

.logo-img {
  width: 36px;
  height: 36px;
  border-radius: 6px;
  object-fit: contain;
}

.logo-text {
  font-size: 16px;
  font-weight: 600;
  color: #00d4ff;
  white-space: nowrap;
  text-shadow: 0 0 10px rgba(0, 212, 255, 0.3);
}

.sidebar-menu {
  border-right: none;
}

.sidebar-menu :deep(.el-menu-item) {
  border-radius: 8px;
  margin: 4px 8px;
  height: 46px;
  line-height: 46px;
}

.sidebar-menu :deep(.el-menu-item:hover) {
  background: rgba(0, 150, 255, 0.1);
}

.sidebar-menu :deep(.el-menu-item.is-active) {
  background: linear-gradient(135deg, rgba(0, 100, 200, 0.2) 0%, rgba(0, 150, 255, 0.1) 100%);
  border: 1px solid rgba(0, 150, 255, 0.3);
}

.header {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: rgba(5, 15, 35, 0.95);
  border-bottom: 1px solid rgba(0, 150, 255, 0.15);
  padding: 0 20px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 15px;
}

.collapse-btn {
  font-size: 20px;
  color: #8899aa;
  cursor: pointer;
  transition: color 0.3s;
}

.collapse-btn:hover {
  color: #00d4ff;
}

.header-left :deep(.el-breadcrumb__inner) {
  color: #8899aa;
}

.header-left :deep(.el-breadcrumb__item:last-child .el-breadcrumb__inner) {
  color: #00d4ff;
}

.header-right {
  display: flex;
  align-items: center;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  color: #8899aa;
}

.username {
  font-size: 14px;
}

.main-content {
  background: #0a1628;
  overflow-y: auto;
}
</style>
