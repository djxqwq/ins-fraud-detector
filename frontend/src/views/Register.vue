<template>
  <div class="register-container">
    <!-- Canvas粒子连线背景 -->
    <canvas ref="canvasRef" class="particle-canvas"></canvas>

    <!-- 网格背景 + 扫描线 -->
    <div class="scan-overlay"></div>

    <div class="register-box">
      <!-- 四角装饰 -->
      <div class="corner corner-tl"></div>
      <div class="corner corner-tr"></div>
      <div class="corner corner-bl"></div>
      <div class="corner corner-br"></div>

      <div class="register-header">
        <div class="logo-icon">
          <img src="/logo.png" alt="logo" class="logo-image" />
          <div class="logo-ring"></div>
        </div>
        <h1 class="title">
          <span class="title-main">{{ displayTitle }}</span>
          <span class="cursor" v-show="showCursor">|</span>
        </h1>
        <p class="subtitle">Create Your Account</p>
        <div class="header-line"></div>
      </div>

      <el-form ref="formRef" :model="form" :rules="rules" class="register-form" label-width="0">
        <el-form-item prop="username">
          <el-input
            v-model="form.username"
            placeholder="请输入账号"
            size="large"
            :prefix-icon="User"
          />
        </el-form-item>

        <el-form-item prop="realName">
          <el-input
            v-model="form.realName"
            placeholder="请输入真实姓名"
            size="large"
            :prefix-icon="UserFilled"
          />
        </el-form-item>

        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码（至少6位）"
            size="large"
            :prefix-icon="Lock"
            show-password
          />
        </el-form-item>

        <el-form-item prop="confirmPassword">
          <el-input
            v-model="form.confirmPassword"
            type="password"
            placeholder="请再次输入密码"
            size="large"
            :prefix-icon="Lock"
            show-password
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" size="large" class="register-btn" :loading="loading" @click="handleRegister">
            <span>注 册</span>
            <div class="btn-glow"></div>
          </el-button>
        </el-form-item>

        <div class="register-footer">
          <span style="color: #5a7a9a;">已有账号？</span>
          <el-link type="primary" @click="goLogin">返回登录</el-link>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { User, UserFilled, Lock, Key } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { register } from '../api'

const router = useRouter()

// 打字机效果
const fullTitle = '注册账号'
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
      setTimeout(() => { showCursor.value = false }, 1000)
    }
  }, 150)
}

onMounted(() => {
  typewriter()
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
  realName: '',
  password: '',
  confirmPassword: ''
})

const validateConfirm = (rule, value, callback) => {
  if (value !== form.password) {
    callback(new Error('两次密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  username: [
    { required: true, message: '请输入账号', trigger: 'blur' },
    { min: 3, max: 20, message: '账号长度3-20位', trigger: 'blur' }
  ],
  realName: [{ required: true, message: '请输入真实姓名', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validateConfirm, trigger: 'blur' }
  ]
}

const handleRegister = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    await register({
      username: form.username,
      password: form.password,
      realName: form.realName
    })
    ElMessage.success('注册成功，请等待管理员审核后登录')
    router.push('/login')
  } catch (err) {
  } finally {
    loading.value = false
  }
}

const goLogin = () => {
  router.push('/login')
}
</script>

<style scoped>
.register-container {
  width: 100%;
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: radial-gradient(ellipse at center, #0d2137 0%, #050d1a 70%);
  position: relative;
  overflow: hidden;
}

.particle-canvas {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 0;
}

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

.register-box {
  width: 440px;
  padding: 40px 40px 35px;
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

.register-box::before {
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

.register-header {
  text-align: center;
  margin-bottom: 30px;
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
  overflow: hidden;
}

.logo-image {
  width: 76px;
  height: 76px;
  object-fit: cover;
  border-radius: 50%;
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

.register-form :deep(.el-input__wrapper) {
  background: rgba(0, 25, 55, 0.6);
  border: 1px solid rgba(0, 150, 255, 0.15);
  box-shadow: none;
  border-radius: 8px;
  transition: all 0.3s;
}

.register-form :deep(.el-input__wrapper:hover) {
  border-color: rgba(0, 150, 255, 0.4);
  background: rgba(0, 30, 65, 0.7);
}

.register-form :deep(.el-input__wrapper.is-focus) {
  border-color: #00aaff;
  box-shadow: 0 0 15px rgba(0, 150, 255, 0.15), inset 0 0 10px rgba(0, 150, 255, 0.05);
}

.register-form :deep(.el-input__inner) {
  color: #e0e6ed;
}

.register-form :deep(.el-input__prefix .el-icon) {
  color: #0096ff;
  font-size: 18px;
}

.register-btn {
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

.register-btn:hover {
  background: linear-gradient(135deg, #0066cc 0%, #00aaff 50%, #0066cc 100%);
  box-shadow: 0 0 30px rgba(0, 150, 255, 0.4), 0 0 60px rgba(0, 100, 255, 0.2);
  transform: translateY(-1px);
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

.register-footer {
  text-align: center;
  margin-top: 10px;
}
</style>