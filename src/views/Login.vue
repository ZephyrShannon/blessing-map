<template>
  <div class="login-container">
    <div class="login-card">
      <div class="login-header">
        <p>选择地址，传递祝福</p>
      </div>

      <div class="login-tabs">
        <button 
          :class="{ active: loginType === 'email' }" 
          @click="loginType = 'email'"
        >
          邮箱登录
        </button>
        <button 
          :class="{ active: loginType === 'wechat' }" 
          @click="loginType = 'wechat'"
        >
          微信登录
        </button>
      </div>

      <div v-if="loginType === 'email'" class="email-login">
        <el-form :model="formData" :rules="rules" ref="formRef">
          <el-form-item prop="email">
            <el-input v-model="formData.email" placeholder="请输入邮箱" />
          </el-form-item>
          <el-form-item prop="password">
            <el-input v-model="formData.password" type="password" placeholder="请输入密码" show-password />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleEmailLogin" :loading="isLoading" :disabled="!isFormValid" style="width: 100%">
              登录
            </el-button>
          </el-form-item>
        </el-form>
        <div class="login-footer">
          <span>还没有账号？</span>
          <a @click="goToRegister">立即注册</a>
        </div>
      </div>

      <div v-else class="wechat-login">
        <div class="login-btn" @click="handleWechatLogin" :disabled="isLoading">
          <i class="wechat-icon"></i>
          <span>{{ isLoading ? '登录中...' : '微信登录' }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessageBox } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

const loginType = ref('email')
const isLoading = ref(false)
const formRef = ref(null)

const formData = ref({
  email: '',
  password: ''
})

const validateEmail = (rule, value, callback) => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!value) {
    callback(new Error('请输入邮箱'))
  } else if (!emailRegex.test(value)) {
    callback(new Error('请输入有效的邮箱地址'))
  } else {
    callback()
  }
}

const validatePassword = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请输入密码'))
  } else {
    callback()
  }
}

const rules = {
  email: [{ validator: validateEmail, trigger: 'blur' }],
  password: [{ validator: validatePassword, trigger: 'blur' }]
}

const isFormValid = computed(() => {
  return formData.value.email && formData.value.password
})

const handleEmailLogin = async () => {
  if (!formRef.value) return
  
  try {
    await formRef.value.validate()
  } catch {
    return
  }

  isLoading.value = true
  try {
    await userStore.emailLogin(formData.value)
    router.push('/')
  } catch (error) {
    ElMessageBox.alert(error.response?.data?.detail || '登录失败，请重试', '错误')
  } finally {
    isLoading.value = false
  }
}

const handleWechatLogin = async () => {
  isLoading.value = true
  try {
    const url = await userStore.wechatLogin()
    const width = 400
    const height = 500
    const left = (window.screen.width - width) / 2
    const top = (window.screen.height - height) / 2
    const win = window.open(url, '_blank', `width=${width},height=${height},left=${left},top=${top}`)
    
    const checkLogin = setInterval(async () => {
      if (win.closed) {
        clearInterval(checkLogin)
        await userStore.checkLogin()
        if (userStore.user) {
          router.push('/')
        } else {
          ElMessageBox.alert('登录失败，请重试', '提示')
        }
      }
    }, 1000)
  } catch (error) {
    ElMessageBox.alert('获取登录链接失败', '错误')
  } finally {
    isLoading.value = false
  }
}

const goToRegister = () => {
  router.push('/register')
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-card {
  background: white;
  border-radius: 16px;
  padding: 40px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  text-align: center;
  width: 400px;
}

.login-header h1 {
  margin: 0 0 10px 0;
  font-size: 28px;
  color: #333;
}

.login-header p {
  margin: 0 0 30px 0;
  color: #999;
  font-size: 14px;
}

.login-tabs {
  display: flex;
  margin-bottom: 30px;
  border-bottom: 2px solid #f0f0f0;
}

.login-tabs button {
  flex: 1;
  padding: 12px;
  border: none;
  background: none;
  font-size: 16px;
  cursor: pointer;
  color: #999;
  transition: all 0.3s;
}

.login-tabs button.active {
  color: #667eea;
  border-bottom: 2px solid #667eea;
  margin-bottom: -2px;
}

.email-login {
  text-align: left;
}

.el-form-item {
  margin-bottom: 20px;
}

.login-footer {
  margin-top: 20px;
  font-size: 14px;
  color: #666;
}

.login-footer a {
  color: #667eea;
  cursor: pointer;
  text-decoration: none;
}

.login-footer a:hover {
  text-decoration: underline;
}

.wechat-login {
  padding: 20px 0;
}

.login-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  background: #07c160;
  color: white;
  padding: 14px 24px;
  border-radius: 30px;
  font-size: 16px;
  cursor: pointer;
  transition: all 0.3s;
  margin: 0 auto;
  width: 200px;
}

.login-btn:hover {
  background: #06ad56;
  transform: translateY(-2px);
}

.login-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.wechat-icon::before {
  content: '';
  display: inline-block;
  width: 24px;
  height: 24px;
  background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='white'%3E%3Cpath d='M8.691 2.188C3.891 2.188 0 5.476 0 9.53c0 2.212 1.17 4.203 3.002 5.55a.59.59 0 01.213.665l-.39 1.48c-.019.07-.048.141-.048.213 0 .163.13.295.29.295a.326.326 0 00.167-.054l1.903-1.114a.864.864 0 01.717-.098 10.16 10.16 0 002.837.403c.276 0 .543-.027.811-.05-.857-2.578.157-4.972 1.932-6.446 1.703-1.415 3.882-1.98 5.853-1.838-.576-3.583-4.196-6.348-8.596-6.348zM5.785 5.991c.642 0 1.162.529 1.162 1.18a1.17 1.17 0 01-1.162 1.178A1.17 1.17 0 014.623 7.17c0-.651.52-1.18 1.162-1.18zm5.813 0c.642 0 1.162.529 1.162 1.18a1.17 1.17 0 01-1.162 1.178 1.17 1.17 0 01-1.162-1.178c0-.651.52-1.18 1.162-1.18zm5.34 2.867c-1.797-.052-3.746.512-5.28 1.786-1.72 1.428-2.687 3.72-1.78 6.22.942 2.453 3.666 4.229 6.884 4.229.826 0 1.622-.12 2.361-.336a.722.722 0 01.598.082l1.584.926a.272.272 0 00.14.047c.134 0 .24-.111.24-.247 0-.06-.023-.12-.038-.177l-.322-1.233a.582.582 0 01-.023-.156.49.49 0 01.201-.398C23.024 18.48 24 16.82 24 14.98c0-3.21-2.931-5.837-6.656-6.088V8.89c-.135-.01-.269-.03-.407-.032zm-2.53 3.274c.535 0 .969.44.969.982a.976.976 0 01-.969.983.976.976 0 01-.969-.983c0-.542.434-.982.97-.982zm4.844 0c.535 0 .969.44.969.982a.976.976 0 01-.969.983.976.976 0 01-.969-.983c0-.542.434-.982.969-.982z'/%3E%3C/svg%3E") no-repeat center;
  background-size: contain;
  margin-right: 10px;
}
</style>