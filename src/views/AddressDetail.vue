<template>
  <div class="address-detail-container">
    <div class="detail-header">
      <button class="back-btn" @click="goBack">← 返回</button>
      <h1>{{ addressStore.currentAddress?.province }} {{ addressStore.currentAddress?.city }}</h1>
    </div>

    <div class="address-info">
      <div class="info-item">
        <span class="label">省份</span>
        <span class="value">{{ addressStore.currentAddress?.province }}</span>
      </div>
      <div class="info-item">
        <span class="label">城市</span>
        <span class="value">{{ addressStore.currentAddress?.city }}</span>
      </div>
      <div class="info-item">
        <span class="label">区县</span>
        <span class="value">{{ addressStore.currentAddress?.district }}</span>
      </div>
      <div class="info-item" v-if="addressStore.currentAddress?.street">
        <span class="label">街道/小区</span>
        <span class="value">{{ addressStore.currentAddress?.street }}</span>
      </div>
      <div class="info-item" v-if="addressStore.currentAddress?.detail">
        <span class="label">详细地址</span>
        <span class="value">{{ addressStore.currentAddress?.detail }}</span>
      </div>
    </div>

    <div class="persons-section">
      <div class="section-header">
        <h3>人员列表</h3>
        <button class="add-person-btn" @click="handleAddPersonClick" :disabled="!userStore.user">+ 添加人员</button>
      </div>

      <div v-if="addressStore.persons.length === 0" class="empty-tip">
        暂无人员，点击上方按钮添加
      </div>

      <div v-for="person in addressStore.persons" :key="person.id" class="person-card">
        <div class="person-header" @click="togglePerson(person.id)">
          <span class="person-name">{{ person.name }}</span>
          <span class="person-count">{{ personBlessings[person.id]?.length || 0 }} 条祝福</span>
          <i class="expand-icon">{{ expandedPerson === person.id ? '▼' : '▶' }}</i>
        </div>

        <div v-if="expandedPerson === person.id" class="person-content">
          <div v-if="!personBlessings[person.id] || personBlessings[person.id].length === 0" class="blessing-empty">
            暂无祝福，发送第一条吧！
          </div>

          <div v-for="blessing in personBlessings[person.id]" :key="blessing.id" class="blessing-item">
            <div class="blessing-header">
              <span class="sender">
                {{ blessing.is_anonymous ? '匿名用户' : (blessing.sender_name || '用户') }}
              </span>
              <span class="time">{{ formatTime(blessing.created_at) }}</span>
            </div>
            <p class="blessing-content">{{ blessing.content }}</p>
            <div class="blessing-actions">
              <button
                class="like-btn"
                :class="{ liked: blessing.is_liked }"
                @click="handleLike(blessing.id, person.id)"
              >
                <i>♥</i> {{ blessing.like_count }}
              </button>
              <button class="reply-btn" @click="toggleReply(blessing.id)">
                <i>💬</i> {{ blessing.reply_count }}
              </button>
            </div>

            <div v-if="showReply === blessing.id" class="reply-section">
              <textarea v-model="replyContent" placeholder="写下你的回复..." class="reply-input"></textarea>
              <div class="reply-options">
                <label>
                  <input type="checkbox" v-model="isAnonymousReply" /> 匿名回复
                </label>
                <button class="send-reply-btn" @click="sendReply(blessing.id)">发送</button>
              </div>
              <div v-if="blessingReplies[blessing.id]" class="reply-list">
                <div v-for="reply in blessingReplies[blessing.id]" :key="reply.id" class="reply-item">
                  <span class="reply-sender">
                    {{ reply.is_anonymous ? '匿名用户' : (reply.sender_name || '用户') }}
                  </span>
                  <span class="reply-time">{{ formatTime(reply.created_at) }}</span>
                  <p>{{ reply.content }}</p>
                </div>
              </div>
            </div>
          </div>

          <div class="send-blessing">
            <textarea v-model="blessingContent" placeholder="写下你的祝福..." class="blessing-input"></textarea>
            <div class="blessing-options">
              <label>
                <input type="checkbox" v-model="isAnonymous" /> 匿名发送
              </label>
              <button class="send-blessing-btn" @click="sendBlessing(person.id)">发送祝福</button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="showAddPerson" class="add-person-modal" @click.self="showAddPerson = false">
      <div class="modal-content">
        <h3>添加人员</h3>
        <el-input v-model="newPersonName" placeholder="请输入人名" />
        <div class="modal-actions">
          <el-button type="primary" @click="addPerson" :disabled="!newPersonName.trim()">确定</el-button>
          <el-button @click="showAddPerson = false">取消</el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAddressStore } from '@/stores/address'
import { useUserStore } from '@/stores/user'
import { blessingApi } from '@/api'
import { ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const addressStore = useAddressStore()
const userStore = useUserStore()

const expandedPerson = ref(null)
const showReply = ref(null)
const showAddPerson = ref(false)
const blessingContent = ref('')
const replyContent = ref('')
const newPersonName = ref('')
const isAnonymous = ref(false)
const isAnonymousReply = ref(false)

const personBlessings = reactive({})
const blessingReplies = reactive({})

onMounted(async () => {
  const addressId = parseInt(route.params.id)
  await addressStore.loadAddressDetail(addressId)
  await addressStore.loadPersons(addressId)
  await loadAllBlessings()
})

const loadAllBlessings = async () => {
  for (const person of addressStore.persons) {
    const res = await blessingApi.list(person.id)
    personBlessings[person.id] = res.data || []
    for (const blessing of personBlessings[person.id]) {
      const replyRes = await blessingApi.listReplies(blessing.id)
      blessingReplies[blessing.id] = replyRes.data || []
    }
  }
}

const goBack = () => {
  router.push('/')
}

const togglePerson = (personId) => {
  expandedPerson.value = expandedPerson.value === personId ? null : personId
}

const addPerson = async () => {
  if (!newPersonName.value.trim()) return
  const addressId = parseInt(route.params.id)
  await addressStore.createPerson(addressId, { name: newPersonName.value })
  newPersonName.value = ''
  showAddPerson.value = false
  await loadAllBlessings()
}

const handleAddPersonClick = () => {
  if (!userStore.user) {
    ElMessageBox.alert('请先登录后添加人员', '提示')
    return
  }
  showAddPerson.value = true
}

const sendBlessing = async (personId) => {
  if (!blessingContent.value.trim()) return
  
  await addressStore.createBlessing(personId, {
    content: blessingContent.value,
    is_anonymous: isAnonymous.value,
    sender_name: isAnonymous.value ? null : userStore.user?.nickname
  })
  
  blessingContent.value = ''
  isAnonymous.value = false
  await loadAllBlessings()
}

const handleLike = async (blessingId, personId) => {
  if (!userStore.user) {
    ElMessageBox.alert('请先登录后点赞', '提示')
    return
  }
  await addressStore.toggleLike(blessingId)
  await loadAllBlessings()
}

const toggleReply = async (blessingId) => {
  showReply.value = showReply.value === blessingId ? null : blessingId
  if (showReply.value === blessingId && !blessingReplies[blessingId]) {
    const res = await blessingApi.listReplies(blessingId)
    blessingReplies[blessingId] = res.data || []
  }
}

const sendReply = async (blessingId) => {
  if (!replyContent.value.trim()) return
  
  await addressStore.createReply(blessingId, {
    content: replyContent.value,
    is_anonymous: isAnonymousReply.value,
    sender_name: isAnonymousReply.value ? null : userStore.user?.nickname
  })
  
  replyContent.value = ''
  isAnonymousReply.value = false
  await loadAllBlessings()
}

const formatTime = (timeStr) => {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN')
}
</script>

<style scoped>
.address-detail-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 20px;
}

.detail-header {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
}

.back-btn {
  padding: 8px 16px;
  background: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 16px;
  margin-right: 20px;
}

.detail-header h1 {
  margin: 0;
  font-size: 24px;
}

.address-info {
  background: white;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.info-item {
  display: flex;
  padding: 10px 0;
  border-bottom: 1px solid #f0f0f0;
}

.info-item:last-child {
  border-bottom: none;
}

.info-item .label {
  width: 80px;
  color: #999;
  font-size: 14px;
}

.info-item .value {
  flex: 1;
  font-size: 14px;
  color: #333;
}

.persons-section {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-header h3 {
  margin: 0;
  font-size: 16px;
}

.add-person-btn {
  padding: 6px 12px;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
}

.empty-tip {
  text-align: center;
  color: #999;
  padding: 30px;
  background: #f5f5f5;
  border-radius: 8px;
}

.person-card {
  border: 1px solid #eee;
  border-radius: 8px;
  margin-bottom: 15px;
  overflow: hidden;
}

.person-header {
  display: flex;
  align-items: center;
  padding: 15px;
  background: #f9f9f9;
  cursor: pointer;
}

.person-name {
  font-size: 16px;
  font-weight: bold;
  flex: 1;
}

.person-count {
  color: #999;
  font-size: 14px;
  margin-right: 10px;
}

.expand-icon {
  font-size: 12px;
  color: #999;
}

.person-content {
  padding: 15px;
}

.blessing-empty {
  text-align: center;
  color: #999;
  padding: 20px;
  background: #f5f5f5;
  border-radius: 8px;
  margin-bottom: 15px;
}

.blessing-item {
  padding: 15px;
  background: #f9f9f9;
  border-radius: 8px;
  margin-bottom: 10px;
}

.blessing-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 10px;
}

.sender {
  font-size: 14px;
  font-weight: bold;
}

.time {
  font-size: 12px;
  color: #999;
}

.blessing-content {
  margin: 0 0 15px 0;
  font-size: 15px;
  line-height: 1.6;
}

.blessing-actions {
  display: flex;
  gap: 20px;
}

.blessing-actions button {
  display: flex;
  align-items: center;
  gap: 5px;
  border: none;
  background: none;
  cursor: pointer;
  font-size: 14px;
  color: #666;
}

.like-btn.liked {
  color: #ff6b6b;
}

.reply-section {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #eee;
}

.reply-input, .blessing-input {
  width: 100%;
  min-height: 80px;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  resize: none;
  font-size: 14px;
  box-sizing: border-box;
}

.reply-options, .blessing-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 10px;
}

.send-reply-btn, .send-blessing-btn {
  padding: 8px 20px;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.reply-list {
  margin-top: 15px;
}

.reply-item {
  padding: 10px;
  background: white;
  border-radius: 6px;
  margin-bottom: 10px;
}

.reply-sender {
  font-size: 13px;
  font-weight: bold;
}

.reply-time {
  font-size: 11px;
  color: #999;
  margin-left: 10px;
}

.reply-item p {
  margin: 5px 0 0 0;
  font-size: 14px;
}

.send-blessing {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #eee;
}

.add-person-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 12px;
  padding: 20px;
  width: 400px;
}

.modal-content h3 {
  margin: 0 0 20px 0;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 20px;
}
</style>
