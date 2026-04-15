<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import {
  Menu as IconMenu,
  DataLine,
  Upload,
  OfficeBuilding,
  Money,
  Brush,
  ChatDotRound,
  InfoFilled
} from '@element-plus/icons-vue'

const route = useRoute()

// 后端连接状态轻量提示
const backendStatus = ref<'checking' | 'online' | 'offline'>('checking')
let statusTimer: ReturnType<typeof setInterval> | null = null

async function checkBackend() {
  try {
    const base = import.meta.env.VITE_API_BASE_URL || ''
    const url = base ? `${base}/health` : '/api/health'
    const res = await fetch(url, { method: 'GET' })
    backendStatus.value = res.ok ? 'online' : 'offline'
  } catch {
    backendStatus.value = 'offline'
  }
}

onMounted(() => {
  checkBackend()
  statusTimer = setInterval(checkBackend, 3000)
})

onUnmounted(() => {
  if (statusTimer) clearInterval(statusTimer)
})
</script>

<template>
  <el-container class="main-layout">
    <el-aside width="220px" class="sidebar">
      <div class="logo">
        <el-icon size="24"><DataLine /></el-icon>
        <span class="title">Job Analysis</span>
      </div>
      <el-menu
        :default-active="route.path"
        router
        class="menu"
        background-color="#f5f7fa"
        text-color="#303133"
        active-text-color="#409eff"
      >
        <el-menu-item index="/">
          <el-icon><icon-menu /></el-icon>
          <span>Dashboard</span>
        </el-menu-item>
        <el-menu-item index="/city">
          <el-icon><OfficeBuilding /></el-icon>
          <span>City Analysis</span>
        </el-menu-item>
        <el-menu-item index="/salary">
          <el-icon><Money /></el-icon>
          <span>Salary Analysis</span>
        </el-menu-item>
        <el-menu-item index="/skills">
          <el-icon><Brush /></el-icon>
          <span>Skills Analysis</span>
        </el-menu-item>
        <el-menu-item index="/ai">
          <el-icon><ChatDotRound /></el-icon>
          <span>AI Assistant</span>
        </el-menu-item>
        <el-menu-item index="/import">
          <el-icon><Upload /></el-icon>
          <span>Import</span>
        </el-menu-item>
        <el-menu-item index="/about">
          <el-icon><InfoFilled /></el-icon>
          <span>About</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="header">
        <h2>招聘岗位与就业分析可视化系统</h2>
        <div class="backend-status" :class="backendStatus">
          <span class="dot" />
          <span class="text">
            {{ backendStatus === 'online' ? '后端已连接' : backendStatus === 'offline' ? '后端未就绪' : '检查中...' }}
          </span>
        </div>
      </el-header>
      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<style scoped>
.main-layout {
  height: 100vh;
}

.sidebar {
  background-color: #f5f7fa;
  border-right: 1px solid #e4e7ed;
  display: flex;
  flex-direction: column;
}

.logo {
  height: 64px;
  display: flex;
  align-items: center;
  padding: 0 20px;
  gap: 12px;
  border-bottom: 1px solid #e4e7ed;
}

.logo .title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.menu {
  border-right: none;
  flex: 1;
}

.header {
  background-color: #ffffff;
  border-bottom: 1px solid #e4e7ed;
  display: flex;
  align-items: center;
  padding-left: 24px;
}

.header h2 {
  margin: 0;
  font-size: 18px;
  font-weight: 500;
  color: #303133;
}

.backend-status {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #606266;
}

.backend-status .dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background-color: #909399;
}

.backend-status.online .dot {
  background-color: #67c23a;
}

.backend-status.offline .dot {
  background-color: #f56c6c;
}

.backend-status.online {
  color: #67c23a;
}

.backend-status.offline {
  color: #f56c6c;
}

.main-content {
  background-color: #f0f2f5;
  padding: 24px;
  overflow-y: auto;
}
</style>
