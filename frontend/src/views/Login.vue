<template>
  <div class="login-container">
    <!-- Canvas粒子连线背景 -->
    <canvas ref="canvasRef" class="particle-canvas"></canvas>

    <!-- 网格背景 + 扫描线 -->
    <div class="scan-overlay"></div>

    <div class="login-box">
      <!-- 四角装饰 -->
      <div class="corner corner-tl"></div>
      <div class="corner corner-tr"></div>
      <div class="corner corner-bl"></div>
      <div class="corner corner-br"></div>

      <div class="login-header">
        <div class="logo-icon">
          <el-icon :size="40"><Key /></el-icon>
          <div class="logo-ring"></div>
        </div>
        <h1 class="title">
          <span class="title-main">{{ displayTitle }}</span>
          <span class="cursor" v-show="showCursor">|</span>
        </h1>
        <p class="subtitle">Insurance Claim Intelligent Risk Control System</p>
        <div class="header-line"></div>
      </div>

      <el-form ref="formRef" :model="form" :rules="rules" class="login-form" @keyup.enter="handleLogin">
        <el-form-item prop="username">
          <el-input
            v-model="form.username"
            placeholder="请输入账号"
            size="large"
            :prefix-icon="User"
          />
        </el-form-item>

        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码"
            size="large"
            :prefix-icon="Lock"
            show-password
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" size="large" class="login-btn" :loading="loading" @click="handleLogin">
            <span>登 录</span>
            <div class="btn-glow"></div>
          </el-button>
        </el-form-item>

        <el-form-item>
          <el-button size="large" class="login-btn demo-btn" @click="handleDemo">
            <span>体验模式</span>
          </el-button>
        </el-form-item>

        <div class="login-footer">
          <span style="color: #5a7a9a;">没有账号？</span>
          <el-link type="primary" @click="goRegister">注册账号</el-link>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { User, Lock, Key } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../store/user'
import { login } from '../api'

const router = useRouter()
const userStore = useUserStore()

// 打字机效果
const fullTitle = '医疗保险理赔智能风控系统'
const displayTitle = ref('')
const showCursor = ref(true)

const typewriter = () => {
  let i = 0
  const timer = setInterval(() => {
    if (i <= fullTitle.length) {
      displayTitle.value = fullTitle.slice(0, i)
      i++
    } else {
      clearInterval(timer)
      setTimeout(() => { showCursor.value = false }, 1500)
    }
  }, 100)
}

// 光标闪烁
let cursorTimer
onMounted(() => {
  typewriter()
  cursorTimer = setInterval(() => {
    // blink handled by CSS
  }, 500)
})

onBeforeUnmount(() => {
  clearInterval(cursorTimer)
})

// Canvas 粒子连线
const canvasRef = ref()
let animationId = null

const initParticles = () => {
  const canvas = canvasRef.value
  const ctx = canvas.getContext('2d')
  canvas.width = window.innerWidth
  canvas.height = window.innerHeight

  const particles = []
  const count = 80

  for (let i = 0; i < count; i++) {
    particles.push({
      x: Math.random() * canvas.width,
      y: Math.random() * canvas.height,
      vx: (Math.random() - 0.5) * 0.5,
      vy: (Math.random() - 0.5) * 0.5,
      r: Math.random() * 2 + 1
    })
  }

  const animate = () => {
    ctx.clearRect(0, 0, canvas.width, canvas.height)

    // 绘制粒子
    particles.forEach(p => {
      p.x += p.vx
      p.y += p.vy
      if (p.x < 0 || p.x > canvas.width) p.vx *= -1
      if (p.y < 0 || p.y > canvas.height) p.vy *= -1

      ctx.beginPath()
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2)
      ctx.fillStyle = 'rgba(0, 180, 255, 0.6)'
      ctx.fill()
    })

    // 绘制连线
    for (let i = 0; i < particles.length; i++) {
      for (let j = i + 1; j < particles.length; j++) {
        const dx = particles[i].x - particles[j].x
        const dy = particles[i].y - particles[j].y
        const dist = Math.sqrt(dx * dx + dy * dy)
        if (dist < 150) {
          ctx.beginPath()
          ctx.moveTo(particles[i].x, particles[i].y)
          ctx.lineTo(particles[j].x, particles[j].y)
          ctx.strokeStyle = `rgba(0, 150, 255, ${0.15 * (1 - dist / 150)})`
          ctx.lineWidth = 0.5
          ctx.stroke()
        }
      }
    }

    animationId = requestAnimationFrame(animate)
  }

  animate()

  const handleResize = () => {
    canvas.width = window.innerWidth
    canvas.height = window.innerHeight
  }
  window.addEventListener('resize', handleResize)
}

onMounted(() => {
  initParticles()
})

onBeforeUnmount(() => {
  if (animationId) cancelAnimationFrame(animationId)
})

const formRef = ref()
const loading = ref(false)
const form = reactive({
  username: '',
  password: ''
})

const rules = {
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const handleLogin = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    const res = await login(form)
    userStore.setToken(res.data.token)
    userStore.setUserInfo(res.data.user)
    ElMessage.success('登录成功')
    router.push('/')
  } catch (err) {
    // 错误已在拦截器处理
  } finally {
    loading.value = false
  }
}

const goRegister = () => {
  router.push('/register')
}

// 体验模式 - 跳过登录直接进入
const handleDemo = () => {
  userStore.setToken('demo-token')
  userStore.setUserInfo({ username: 'demo', realName: '体验用户', role: 'superadmin' })
  ElMessage.success('进入体验模式')
  router.push('/')
}
</script>

<style scoped>
.login-container {
  width: 100%;
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: radial-gradient(ellipse at center, #0d2137 0%, #050d1a 70%);
  position: relative;
  overflow: hidden;
}

/* Canvas粒子 */
.particle-canvas {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 0;
}

/* 扫描线覆盖层 */
.scan-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image:
    linear-gradient(rgba(0, 150, 255, 0.02) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0, 150, 255, 0.02) 1px, transparent 1px);
  background-size: 60px 60px;
  pointer-events: none;
  z-index: 1;
}

.scan-overlay::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: linear-gradient(90deg, transparent, rgba(0, 200, 255, 0.3), transparent);
  animation: scanDown 6s ease-in-out infinite;
}

@keyframes scanDown {
  0% { top: -5%; }
  100% { top: 105%; }
}

/* 登录卡片 */
.login-box {
  width: 440px;
  padding: 45px 40px;
  background: linear-gradient(135deg, rgba(8, 25, 55, 0.92) 0%, rgba(4, 15, 35, 0.95) 100%);
  border: 1px solid rgba(0, 150, 255, 0.2);
  border-radius: 16px;
  box-shadow:
    0 0 60px rgba(0, 100, 200, 0.15),
    0 0 120px rgba(0, 50, 150, 0.1),
    inset 0 1px 0 rgba(0, 150, 255, 0.1);
  position: relative;
  z-index: 2;
  backdrop-filter: blur(20px);
}

/* 四角装饰 */
.corner {
  position: absolute;
  width: 20px;
  height: 20px;
  border-color: rgba(0, 200, 255, 0.5);
  border-style: solid;
  border-width: 0;
}
.corner-tl { top: -1px; left: -1px; border-top-width: 2px; border-left-width: 2px; border-top-left-radius: 16px; }
.corner-tr { top: -1px; right: -1px; border-top-width: 2px; border-right-width: 2px; border-top-right-radius: 16px; }
.corner-bl { bottom: -1px; left: -1px; border-bottom-width: 2px; border-left-width: 2px; border-bottom-left-radius: 16px; }
.corner-br { bottom: -1px; right: -1px; border-bottom-width: 2px; border-right-width: 2px; border-bottom-right-radius: 16px; }

/* 顶部光条 */
.login-box::before {
  content: '';
  position: absolute;
  top: -1px;
  left: 15%;
  right: 15%;
  height: 2px;
  background: linear-gradient(90deg, transparent, #00d4ff, transparent);
  animation: glowPulse 3s ease-in-out infinite;
}

@keyframes glowPulse {
  0%, 100% { opacity: 0.5; }
  50% { opacity: 1; }
}

/* Logo */
.login-header {
  text-align: center;
  margin-bottom: 35px;
}

.logo-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, rgba(0, 100, 200, 0.15) 0%, rgba(0, 150, 255, 0.08) 100%);
  border: 2px solid rgba(0, 150, 255, 0.3);
  color: #00d4ff;
  margin-bottom: 18px;
  position: relative;
  box-shadow: 0 0 30px rgba(0, 150, 255, 0.2);
  animation: logoFloat 4s ease-in-out infinite;
}

@keyframes logoFloat {
  0%, 100% { transform: translateY(0); box-shadow: 0 0 30px rgba(0, 150, 255, 0.2); }
  50% { transform: translateY(-5px); box-shadow: 0 0 40px rgba(0, 150, 255, 0.3); }
}

.logo-ring {
  position: absolute;
  top: -6px;
  left: -6px;
  right: -6px;
  bottom: -6px;
  border: 1px solid rgba(0, 150, 255, 0.15);
  border-radius: 50%;
  animation: ringRotate 8s linear infinite;
}

.logo-ring::before {
  content: '';
  position: absolute;
  top: -2px;
  left: 50%;
  width: 4px;
  height: 4px;
  background: #00d4ff;
  border-radius: 50%;
  box-shadow: 0 0 6px #00d4ff;
}

@keyframes ringRotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.title {
  font-size: 22px;
  font-weight: 600;
  color: #e0f0ff;
  margin-bottom: 8px;
  min-height: 30px;
}

.title-main {
  text-shadow: 0 0 15px rgba(0, 150, 255, 0.4);
}

.cursor {
  color: #00d4ff;
  animation: blink 1s step-end infinite;
  font-weight: 300;
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}

.subtitle {
  font-size: 11px;
  color: #4a6a8a;
  letter-spacing: 2px;
  text-transform: uppercase;
}

.header-line {
  width: 60%;
  height: 1px;
  margin: 15px auto 0;
  background: linear-gradient(90deg, transparent, rgba(0, 150, 255, 0.3), transparent);
}

/* 表单 */
.login-form :deep(.el-input__wrapper) {
  background: rgba(0, 25, 55, 0.6);
  border: 1px solid rgba(0, 150, 255, 0.15);
  box-shadow: none;
  border-radius: 8px;
  transition: all 0.3s;
}

.login-form :deep(.el-input__wrapper:hover) {
  border-color: rgba(0, 150, 255, 0.4);
  background: rgba(0, 30, 65, 0.7);
}

.login-form :deep(.el-input__wrapper.is-focus) {
  border-color: #00aaff;
  box-shadow: 0 0 15px rgba(0, 150, 255, 0.15), inset 0 0 10px rgba(0, 150, 255, 0.05);
}

.login-form :deep(.el-input__inner) {
  color: #e0e6ed;
}

.login-form :deep(.el-input__prefix .el-icon) {
  color: #0096ff;
  font-size: 18px;
}

/* 按钮 */
.login-btn {
  width: 100%;
  height: 46px;
  font-size: 16px;
  letter-spacing: 10px;
  background: linear-gradient(135deg, #0055bb 0%, #0088ee 50%, #0055bb 100%);
  border: none;
  border-radius: 8px;
  transition: all 0.4s;
  position: relative;
  overflow: hidden;
}

.login-btn:hover {
  background: linear-gradient(135deg, #0066cc 0%, #00aaff 50%, #0066cc 100%);
  box-shadow: 0 0 30px rgba(0, 150, 255, 0.4), 0 0 60px rgba(0, 100, 255, 0.2);
  transform: translateY(-1px);
}

.login-btn:active {
  transform: translateY(0);
}

.btn-glow {
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
  animation: btnShine 3s ease-in-out infinite;
}

@keyframes btnShine {
  0% { left: -100%; }
  50% { left: 100%; }
  100% { left: 100%; }
}

.demo-btn {
  background: transparent;
  border: 1px solid rgba(0, 150, 255, 0.3);
  letter-spacing: 5px;
}

.demo-btn:hover {
  background: rgba(0, 100, 200, 0.15);
  border-color: rgba(0, 200, 255, 0.5);
  box-shadow: 0 0 20px rgba(0, 150, 255, 0.2);
}

.login-footer {
  text-align: center;
  margin-top: 10px;
}
</style>
