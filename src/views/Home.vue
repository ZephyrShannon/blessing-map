<template>
  <div class="home-container">
    <div class="map-background">
      <div ref="mapContainer" class="china-map-chart"></div>
      <div v-if="!mapLoaded" class="map-loading">地图加载中...</div>
      <button v-if="currentProvince" class="back-btn" @click="backToChina">
        {{ currentCity ? '返回省级地图' : '返回全国地图' }}
      </button>
    </div>

    <div class="sidebar">
      <div class="sidebar-header">
        <div v-if="userStore.user" class="user-info" @click="goToProfile">
          <img v-if="userStore.user?.avatar" :src="userStore.user.avatar" class="avatar" />
          <span class="nickname">{{ userStore.user?.nickname || '用户' }}</span>
        </div>
        <div v-else class="login-info">
          <button class="login-btn" @click="goToLogin">登录</button>
        </div>
        <button v-if="userStore.user" class="logout-btn" @click="handleLogout">退出</button>
      </div>

      <div class="section">
        <h3>{{ userStore.user ? '我的地址' : '地址列表' }}</h3>
        <div v-if="addressStore.addresses.length === 0" class="empty-tip">
          {{ userStore.user ? '暂无地址，点击下方按钮添加' : '暂无地址数据' }}
        </div>
        <div
          v-for="addr in addressStore.addresses"
          :key="addr.id"
          class="address-item"
          @click="goToAddress(addr.id)"
        >
          <div class="address-text">
            <span>{{ addr.province }} {{ addr.city }} {{ addr.district }}</span>
            <span v-if="addr.street" class="street">{{ addr.street }}</span>
          </div>
          <div class="address-actions">
            <button
              v-if="userStore.user"
              class="favorite-btn"
              :class="{ favorited: isFavorited(addr.id) }"
              @click.stop="toggleFavorite(addr.id)"
            >
              {{ isFavorited(addr.id) ? '★' : '☆' }}
            </button>
            <button v-if="userStore.user && addr.user_id === userStore.user.id" @click.stop="editAddress(addr)">编辑</button>
            <button v-if="userStore.user && addr.user_id === userStore.user.id" @click.stop="deleteAddress(addr.id)">删除</button>
          </div>
        </div>
        <button
          v-if="userStore.user"
          class="add-btn"
          @click="handleAddAddressClick"
        >
          + 添加地址
        </button>
      </div>
    </div>

    <AddressSelector
      v-if="showAddAddress"
      @close="showAddAddress = false"
      @confirm="handleAddAddress"
    />

    <AddressSelector
      v-if="editingAddress"
      :address="editingAddress"
      @close="editingAddress = null"
      @confirm="handleUpdateAddress"
    />

    <div v-if="showDistrictAddresses" class="modal-overlay" @click="showDistrictAddresses = false">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>{{ currentProvince.value }} {{ currentCity.value }} {{ selectedDistrict.value }} - 地址列表</h3>
          <button class="close-btn" @click="showDistrictAddresses = false">×</button>
        </div>
        <div class="modal-body">
          <div class="search-bar">
            <input
              v-model="searchKeyword"
              type="text"
              placeholder="搜索地址..."
              @keyup.enter="handleSearch"
            />
            <button @click="handleSearch">搜索</button>
          </div>
          <table class="address-table">
            <thead>
              <tr>
                <th>地址</th>
                <th>创建者</th>
                <th>创建时间</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="addr in districtAddresses" :key="addr.id">
                <td>{{ addr.district }} {{ addr.street }} {{ addr.detail }}</td>
                <td>{{ addr.user_nickname || '匿名' }}</td>
                <td>{{ formatDate(addr.created_at) }}</td>
                <td><button @click="goToAddress(addr.id)">查看详情</button></td>
              </tr>
              <tr v-if="districtAddresses.length === 0">
                <td colspan="4" class="empty-cell">暂无地址数据</td>
              </tr>
            </tbody>
          </table>
          <div class="pagination">
            <button @click="currentPage > 1 && (currentPage--, loadDistrictAddresses())" :disabled="currentPage <= 1">上一页</button>
            <span>第 {{ currentPage }} / {{ Math.ceil(totalCount / pageSize) }} 页</span>
            <button @click="currentPage < Math.ceil(totalCount / pageSize) && (currentPage++, loadDistrictAddresses())" :disabled="currentPage >= Math.ceil(totalCount / pageSize)">下一页</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useAddressStore } from '@/stores/address'
import AddressSelector from '@/components/Address/AddressSelector.vue'
import { ElMessageBox } from 'element-plus'
import * as echarts from 'echarts'
import axios from 'axios'

const router = useRouter()
const userStore = useUserStore()
const addressStore = useAddressStore()

const showAddAddress = ref(false)
const editingAddress = ref(null)
const mapLoaded = ref(false)
const mapContainer = ref(null)
const favorites = ref(new Set())
const currentProvince = ref(null)
const currentCity = ref(null)
const showDistrictAddresses = ref(false)
const selectedDistrict = ref(null)
const districtAddresses = ref([])
const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const totalCount = ref(0)
let chartInstance = null
let resizeObserver = null

const provinceMap = {
  '北京市': { adcode: '110000', filename: 'beijing' },
  '上海市': { adcode: '310000', filename: 'shanghai' },
  '广东省': { adcode: '440000', filename: 'guangdong' },
  '浙江省': { adcode: '330000', filename: 'zhejiang' },
  '江苏省': { adcode: '320000', filename: 'jiangsu' }
}

const cityMap = {
  '广州市': { adcode: '440100', filename: 'guangzhou' },
  '深圳市': { adcode: '440300', filename: 'shenzhen' },
  '东莞市': { adcode: '441900', filename: 'dongguan' },
  '佛山市': { adcode: '440600', filename: 'foshan' },
  '珠海市': { adcode: '440400', filename: 'zhuhai' }
}

const getCityFileName = (cityName) => {
  const cityInfo = cityMap[cityName] || cityMap[cityName + '市'] || cityMap[cityName.replace('市', '')]
  return cityInfo ? { adcode: cityInfo.adcode, filename: cityInfo.filename } : null
}

const getProvinceInfo = (provinceName) => {
  return provinceMap[provinceName] || null
}

const loadMapData = async (adcode, filename) => {
  // 优先从本地加载，如果失败则从在线API加载
  try {
    const response = await fetch(`/map/${filename}.json`)
    if (response.ok) {
      return await response.json()
    }
  } catch (e) {
    console.warn('本地地图加载失败，尝试在线加载')
  }

  // 从阿里云DataV在线加载
  const onlineUrl = `https://geo.datav.aliyun.com/areas_v3/bound/${adcode}_full.json`
  const onlineResponse = await fetch(onlineUrl)
  if (!onlineResponse.ok) {
    throw new Error('在线地图加载失败')
  }
  return await onlineResponse.json()
}

const isFavorited = (addressId) => {
  return favorites.value.has(addressId)
}

const toggleFavorite = async (addressId) => {
  try {
    const res = await axios.post(`/api/favorites/${addressId}`)
    if (res.data.favorited) {
      favorites.value.add(addressId)
    } else {
      favorites.value.delete(addressId)
    }
  } catch (error) {
    console.error('收藏操作失败:', error)
  }
}

const loadFavorites = async () => {
  if (!userStore.user) return
  try {
    const res = await axios.get('/api/favorites')
    favorites.value = new Set(res.data.map(f => f.address_id))
  } catch (error) {
    console.error('加载收藏失败:', error)
  }
}

const getMapOption = (addresses, mapName = 'china') => {
  const isChina = mapName === 'china'
  const provinceMapValues = Object.values(provinceMap)
  const isProvinceMap = provinceMapValues.includes(mapName)

  const regionCount = {}
  addresses.forEach(addr => {
    let region = ''
    if (isChina) {
      region = addr.province
    } else if (isProvinceMap) {
      region = addr.city
    } else {
      region = addr.district
    }
    if (region) {
      regionCount[region] = (regionCount[region] || 0) + 1
    }
  })

  const data = Object.entries(regionCount).map(([name, value]) => ({
    name,
    value
  }))

  const hasData = data.length > 0

  return {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item',
      formatter: (params) => {
        if (params.value) {
          return `${params.name}<br/>地址数量: ${params.value}`
        }
        return params.name
      }
    },
    ...(hasData ? {
      visualMap: {
        min: 0,
        max: Math.max(...data.map(d => d.value), 1),
        left: 'left',
        bottom: '20px',
        text: ['高', '低'],
        calculable: true,
        inRange: {
          color: ['#e0f3f8', '#abd9e9', '#74add1', '#4575b4', '#313695']
        },
        textStyle: {
          color: '#fff'
        }
      }
    } : {}),
    geo: {
      map: mapName,
      roam: true,
      zoom: isChina ? 1.2 : 1.5,
      label: {
        show: true,
        color: '#fff',
        fontSize: isChina ? 10 : 12
      },
      itemStyle: {
        areaColor: 'rgba(255,255,255,0.1)',
        borderColor: 'rgba(255,255,255,0.3)',
        borderWidth: 1
      },
      emphasis: {
        label: {
          show: true,
          color: '#fff'
        },
        itemStyle: {
          areaColor: 'rgba(102, 126, 234, 0.6)'
        }
      }
    },
    series: [
      {
        name: '地址分布',
        type: 'map',
        geoIndex: 0,
        data: data
      }
    ]
  }
}

const initChart = async () => {
  if (!mapContainer.value) return

  chartInstance = echarts.init(mapContainer.value)

  try {
    const response = await fetch('/map/china.json')
    const chinaJson = await response.json()
    echarts.registerMap('china', chinaJson)

    let allAddresses = []
    try {
      const addrResponse = await fetch('/api/addresses/public')
      if (addrResponse.ok) {
        allAddresses = await addrResponse.json()
      }
    } catch (e) {
      console.warn('无法获取地址数据:', e)
    }

    const option = getMapOption(allAddresses)
    chartInstance.setOption(option)
    mapLoaded.value = true

    chartInstance.on('click', (params) => {
      if (params.componentType === 'series' || params.componentType === 'geo') {
        handleMapClick(params)
      }
    })

    resizeObserver = new ResizeObserver(() => {
      chartInstance?.resize()
    })
    resizeObserver.observe(mapContainer.value)
  } catch (error) {
    console.error('地图初始化失败:', error)
    mapLoaded.value = false
  }
}

const handleMapClick = async (params) => {
  const regionName = params.name

  if (!currentProvince.value && !currentCity.value) {
    const provinceInfo = getProvinceInfo(regionName)
    if (!provinceInfo) {
      ElMessageBox.alert('该省份地图数据暂未加载', '提示')
      return
    }

    try {
      const provinceJson = await loadMapData(provinceInfo.adcode, provinceInfo.filename)

      echarts.registerMap(provinceInfo.filename, provinceJson)
      currentProvince.value = regionName

      const provinceAddresses = addressStore.addresses.filter(
        addr => addr.province === regionName
      )

      const option = getMapOption(provinceAddresses, provinceInfo.filename)
      chartInstance.setOption(option)
    } catch (error) {
      console.error('加载省份地图失败:', error)
      ElMessageBox.alert('加载省份地图失败', '错误')
    }
  } else if (currentProvince.value && !currentCity.value) {
    const cityInfo = getCityFileName(regionName)
    if (!cityInfo) {
      ElMessageBox.alert('该城市地图数据暂未加载', '提示')
      return
    }

    try {
      const cityJson = await loadMapData(cityInfo.adcode, cityInfo.filename)

      echarts.registerMap(cityInfo.filename, cityJson)
      currentCity.value = regionName

      const cityAddresses = addressStore.addresses.filter(
        addr => addr.province === currentProvince.value && addr.city === regionName
      )

      const option = getMapOption(cityAddresses, cityInfo.filename)
      chartInstance.setOption(option)
    } catch (error) {
      console.error('加载城市地图失败:', error)
      ElMessageBox.alert('加载城市地图失败', '错误')
    }
  } else if (currentProvince.value && currentCity.value) {
    selectedDistrict.value = regionName
    currentPage.value = 1
    await loadDistrictAddresses()
    showDistrictAddresses.value = true
  }
}

const backToChina = async () => {
  if (currentCity.value) {
    currentCity.value = null
    const provinceInfo = getProvinceInfo(currentProvince.value)
    if (provinceInfo) {
      const provinceAddresses = addressStore.addresses.filter(
        addr => addr.province === currentProvince.value
      )
      const option = getMapOption(provinceAddresses, provinceInfo.filename)
      chartInstance.setOption(option)
    }
  } else if (currentProvince.value) {
    currentProvince.value = null
    const option = getMapOption(addressStore.addresses, 'china')
    chartInstance.setOption(option)
  }
}

const loadDistrictAddresses = async () => {
  try {
    const params = new URLSearchParams({
      province: currentProvince.value,
      city: currentCity.value,
      district: selectedDistrict.value,
      keyword: searchKeyword.value,
      page: currentPage.value,
      page_size: pageSize.value
    })
    const res = await axios.get(`/api/addresses/search?${params}`)
    districtAddresses.value = res.data.items
    totalCount.value = res.data.total
  } catch (error) {
    console.error('加载区县地址失败:', error)
    districtAddresses.value = []
    totalCount.value = 0
  }
}

const handleSearch = () => {
  currentPage.value = 1
  loadDistrictAddresses()
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
}

const goToProfile = () => {
  router.push('/profile')
}

const goToLogin = () => {
  router.push('/login')
}

const handleLogout = async () => {
  await userStore.logout()
  router.push('/login')
}

const handleAddAddressClick = () => {
  if (!userStore.user) {
    ElMessageBox.alert('请先登录后添加地址', '提示')
    return
  }
  editingAddress.value = null
  showAddAddress.value = true
}

const goToAddress = (id) => {
  router.push(`/address/${id}`)
}

const editAddress = (addr) => {
  editingAddress.value = addr
}

const deleteAddress = async (id) => {
  try {
    await ElMessageBox.confirm('确定删除这个地址吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await addressStore.deleteAddress(id)
  } catch {}
}

const handleAddAddress = async (data) => {
  await addressStore.createAddress(data)
  showAddAddress.value = false
}

const handleUpdateAddress = async (data) => {
  await addressStore.updateAddress(editingAddress.value.id, data)
  editingAddress.value = null
}

onMounted(async () => {
  await addressStore.loadAllAddresses()
  await loadFavorites()
  await nextTick()
  await initChart()
})

onUnmounted(() => {
  resizeObserver?.disconnect()
  chartInstance?.dispose()
})
</script>

<style scoped>
.home-container {
  min-height: 100vh;
  position: relative;
}

.map-background {
  position: fixed;
  top: 0;
  left: 0;
  right: 360px;
  bottom: 0;
  background: linear-gradient(135deg, #1e3c72 0%, #2a5298 50%, #1e3c72 100%);
  z-index: 0;
}

.china-map-chart {
  width: 100%;
  height: 100%;
}

.map-loading {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  color: white;
  font-size: 18px;
}

.back-btn {
  position: absolute;
  top: 20px;
  left: 20px;
  padding: 10px 20px;
  background: rgba(255,255,255,0.9);
  color: #333;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  z-index: 10;
  box-shadow: 0 2px 8px rgba(0,0,0,0.2);
}

.back-btn:hover {
  background: white;
}

.sidebar {
  position: fixed;
  top: 0;
  right: 0;
  width: 360px;
  height: 100vh;
  background: rgba(255,255,255,0.95);
  backdrop-filter: blur(10px);
  z-index: 100;
  overflow-y: auto;
  box-shadow: -5px 0 20px rgba(0,0,0,0.1);
}

.sidebar-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #eee;
}

.login-info {
  display: flex;
  align-items: center;
}

.login-btn {
  padding: 8px 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.login-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
}

.user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
}

.avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  margin-right: 10px;
}

.nickname {
  font-size: 16px;
  font-weight: bold;
}

.logout-btn {
  padding: 6px 12px;
  background: #ff6b6b;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
}

.section {
  padding: 20px;
}

.section h3 {
  margin: 0 0 15px 0;
  font-size: 16px;
  color: #333;
}

.empty-tip {
  text-align: center;
  color: #999;
  padding: 30px;
  background: #f5f5f5;
  border-radius: 8px;
}

.address-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  background: #f9f9f9;
  border-radius: 8px;
  margin-bottom: 10px;
  cursor: pointer;
  transition: all 0.3s;
}

.address-item:hover {
  background: #f0f0f0;
}

.address-text {
  flex: 1;
}

.address-text span:first-child {
  display: block;
  font-size: 14px;
  color: #333;
}

.street {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}

.address-actions {
  display: flex;
  gap: 8px;
}

.address-actions button {
  padding: 4px 8px;
  font-size: 12px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.favorite-btn {
  background: #f0f0f0;
  color: #999;
  font-size: 16px;
  padding: 4px 10px;
}

.favorite-btn.favorited {
  background: #ff9800;
  color: white;
}

.address-actions button:nth-child(2) {
  background: #409eff;
  color: white;
}

.address-actions button:last-child {
  background: #f56c6c;
  color: white;
}

.add-btn {
  width: 100%;
  padding: 12px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  cursor: pointer;
  margin-top: 10px;
  transition: all 0.3s;
}

.add-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
}

.add-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  z-index: 200;
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-content {
  background: white;
  border-radius: 12px;
  width: 90%;
  max-width: 800px;
  max-height: 80vh;
  overflow: hidden;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #eee;
}

.modal-header h3 {
  margin: 0;
  font-size: 18px;
}

.close-btn {
  width: 30px;
  height: 30px;
  border: none;
  background: #f0f0f0;
  border-radius: 50%;
  font-size: 20px;
  cursor: pointer;
}

.modal-body {
  padding: 20px;
  max-height: calc(80vh - 80px);
  overflow-y: auto;
}

.search-bar {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.search-bar input {
  flex: 1;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
}

.search-bar button {
  padding: 10px 20px;
  background: #409eff;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.address-table {
  width: 100%;
  border-collapse: collapse;
}

.address-table th,
.address-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #eee;
}

.address-table th {
  background: #f5f5f5;
  font-weight: bold;
}

.empty-cell {
  text-align: center;
  color: #999;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
  margin-top: 20px;
}

.pagination button {
  padding: 8px 16px;
  border: 1px solid #ddd;
  border-radius: 6px;
  cursor: pointer;
}

.pagination button:disabled {
  background: #f0f0f0;
  cursor: not-allowed;
}
</style>