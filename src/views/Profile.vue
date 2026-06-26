<template>
  <div class="profile-container">
    <div class="profile-header">
      <button class="back-btn" @click="goBack">
        <i>←</i> 返回
      </button>
      <h1>个人中心</h1>
    </div>

    <div class="profile-card">
      <div class="avatar-section">
        <img v-if="userStore.user?.avatar" :src="userStore.user.avatar" class="avatar" />
        <div v-else class="avatar-placeholder">
          {{ userStore.user?.nickname?.charAt(0) || '用' }}
        </div>
      </div>
      <div class="user-info">
        <h2>{{ userStore.user?.nickname || '用户' }}</h2>
        <p>{{ userStore.user?.phone || '未绑定手机号' }}</p>
      </div>
    </div>

    <div class="form-section">
      <h3>编辑资料</h3>
      <el-form :model="formData" label-width="80px">
        <el-form-item label="昵称">
          <el-input v-model="formData.nickname" />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="formData.phone" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="saveProfile" :loading="userStore.isLoading">
            保存
          </el-button>
        </el-form-item>
      </el-form>
    </div>

    <div class="stats-section">
      <h3>我的数据</h3>
      <div class="stats-grid">
        <div class="stat-item">
          <span class="stat-value">{{ addressStore.addresses.length }}</span>
          <span class="stat-label">地址数量</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ totalPersons }}</span>
          <span class="stat-label">人员数量</span>
        </div>
      </div>
    </div>

    <button class="logout-btn" @click="handleLogout">退出登录</button>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useAddressStore } from '@/stores/address'
import { ElMessageBox } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()
const addressStore = useAddressStore()

const formData = ref({
  nickname: '',
  phone: ''
})

const totalPersons = ref(0)

onMounted(async () => {
  if (userStore.user) {
    formData.value = {
      nickname: userStore.user.nickname || '',
      phone: userStore.user.phone || ''
    }
  }
  await addressStore.loadAddresses()
})

const goBack = () => {
  router.push('/')
}

const saveProfile = async () => {
  try {
    await userStore.updateUser(formData.value)
    ElMessageBox.alert('保存成功', '提示', { type: 'success' })
  } catch (error) {
    ElMessageBox.alert('保存失败', '错误')
  }
}

const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确定退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await userStore.logout()
    router.push('/login')
  } catch {}
}
</script>

<style scoped>
.profile-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 20px;
}

.profile-header {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
}

.back-btn {
  display: flex;
  align-items: center;
  padding: 8px 16px;
  background: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 16px;
  margin-right: 20px;
}

.back-btn i {
  margin-right: 5px;
}

.profile-header h1 {
  margin: 0;
  font-size: 24px;
}

.profile-card {
  background: white;
  border-radius: 12px;
  padding: 30px;
  display: flex;
  align-items: center;
  margin-bottom: 20px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.avatar-section {
  margin-right: 20px;
}

.avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
}

.avatar-placeholder {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  font-weight: bold;
}

.user-info h2 {
  margin: 0 0 8px 0;
  font-size: 20px;
}

.user-info p {
  margin: 0;
  color: #999;
  font-size: 14px;
}

.form-section {
  background: white;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.form-section h3 {
  margin: 0 0 20px 0;
  font-size: 16px;
}

.stats-section {
  background: white;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.stats-section h3 {
  margin: 0 0 20px 0;
  font-size: 16px;
}

.stats-grid {
  display: flex;
  gap: 20px;
}

.stat-item {
  flex: 1;
  text-align: center;
  padding: 20px;
  background: #f9f9f9;
  border-radius: 8px;
}

.stat-value {
  display: block;
  font-size: 28px;
  font-weight: bold;
  color: #667eea;
}

.stat-label {
  font-size: 14px;
  color: #999;
}

.logout-btn {
  width: 100%;
  padding: 14px;
  background: #ff6b6b;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  cursor: pointer;
}
</style>
