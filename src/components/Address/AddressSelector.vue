<template>
  <div class="address-modal" @click.self="handleClose">
    <div class="modal-content">
      <div class="modal-header">
        <h2>{{ address ? '编辑地址' : '添加地址' }}</h2>
        <button class="close-btn" @click="handleClose">×</button>
      </div>

      <el-form :model="formData" label-width="80px">
        <el-form-item label="省份">
          <el-select v-model="formData.province" placeholder="请选择省份" @change="handleProvinceChange">
            <el-option v-for="p in provinces" :key="p.name" :label="p.name" :value="p.name" />
          </el-select>
        </el-form-item>

        <el-form-item label="城市">
          <el-select v-model="formData.city" placeholder="请选择城市" @change="handleCityChange" :disabled="!formData.province">
            <el-option v-for="c in cities" :key="c" :label="c" :value="c" />
          </el-select>
        </el-form-item>

        <el-form-item label="区县">
          <el-select v-model="formData.district" placeholder="请选择区县" :disabled="!formData.city">
            <el-option v-for="d in districts" :key="d" :label="d" :value="d" />
          </el-select>
        </el-form-item>

        <el-form-item label="街道/小区">
          <el-input v-model="formData.street" placeholder="手动输入街道或小区" />
        </el-form-item>

        <el-form-item label="详细地址">
          <el-input v-model="formData.detail" type="textarea" placeholder="详细地址（可选）" />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handleConfirm" :disabled="!isValid">确定</el-button>
          <el-button @click="handleClose">取消</el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'

const props = defineProps({
  address: Object
})

const emit = defineEmits(['close', 'confirm'])

const provinces = [
  '北京', '天津', '河北', '山西', '内蒙古', '辽宁', '吉林', '黑龙江',
  '上海', '江苏', '浙江', '安徽', '福建', '江西', '山东', '河南',
  '湖北', '湖南', '广东', '广西', '海南', '重庆', '四川', '贵州',
  '云南', '西藏', '陕西', '甘肃', '青海', '宁夏', '新疆', '台湾'
]

const cityMap = {
  '北京': ['东城区', '西城区', '朝阳区', '海淀区', '丰台区', '石景山区', '通州区', '顺义区', '昌平区'],
  '天津': ['和平区', '河东区', '河西区', '南开区', '河北区', '红桥区', '东丽区', '西青区', '津南区'],
  '河北': ['石家庄', '唐山', '秦皇岛', '邯郸', '邢台', '保定', '张家口', '承德', '沧州', '廊坊', '衡水'],
  '山西': ['太原', '大同', '阳泉', '长治', '晋城', '朔州', '晋中', '运城', '忻州', '临汾', '吕梁'],
  '内蒙古': ['呼和浩特', '包头', '乌海', '赤峰', '通辽', '鄂尔多斯', '呼伦贝尔', '巴彦淖尔', '乌兰察布'],
  '辽宁': ['沈阳', '大连', '鞍山', '抚顺', '本溪', '丹东', '锦州', '营口', '阜新', '辽阳', '盘锦', '铁岭', '朝阳', '葫芦岛'],
  '吉林': ['长春', '吉林', '四平', '辽源', '通化', '白山', '松原', '白城', '延边'],
  '黑龙江': ['哈尔滨', '齐齐哈尔', '鸡西', '鹤岗', '双鸭山', '大庆', '伊春', '佳木斯', '七台河', '牡丹江', '黑河', '绥化', '大兴安岭'],
  '上海': ['黄浦区', '徐汇区', '长宁区', '静安区', '普陀区', '虹口区', '杨浦区', '闵行区', '宝山区', '嘉定区', '浦东新区'],
  '江苏': ['南京', '无锡', '徐州', '常州', '苏州', '南通', '连云港', '淮安', '盐城', '扬州', '镇江', '泰州', '宿迁'],
  '浙江': ['杭州', '宁波', '温州', '嘉兴', '湖州', '绍兴', '金华', '衢州', '舟山', '台州', '丽水'],
  '安徽': ['合肥', '芜湖', '蚌埠', '淮南', '马鞍山', '淮北', '铜陵', '安庆', '黄山', '滁州', '阜阳', '宿州', '六安', '亳州', '池州', '宣城'],
  '福建': ['福州', '厦门', '莆田', '三明', '泉州', '漳州', '南平', '龙岩', '宁德'],
  '江西': ['南昌', '景德镇', '萍乡', '九江', '新余', '鹰潭', '赣州', '吉安', '宜春', '抚州', '上饶'],
  '山东': ['济南', '青岛', '淄博', '枣庄', '东营', '烟台', '潍坊', '济宁', '泰安', '威海', '日照', '莱芜', '临沂', '德州', '聊城', '滨州', '菏泽'],
  '河南': ['郑州', '开封', '洛阳', '平顶山', '安阳', '鹤壁', '新乡', '焦作', '濮阳', '许昌', '漯河', '三门峡', '南阳', '商丘', '信阳', '周口', '驻马店'],
  '湖北': ['武汉', '黄石', '十堰', '宜昌', '襄阳', '鄂州', '荆门', '孝感', '荆州', '黄冈', '咸宁', '随州', '恩施'],
  '湖南': ['长沙', '株洲', '湘潭', '衡阳', '邵阳', '岳阳', '常德', '张家界', '益阳', '郴州', '永州', '怀化', '娄底', '湘西'],
  '广东': ['广州', '韶关', '深圳', '珠海', '汕头', '佛山', '江门', '湛江', '茂名', '肇庆', '惠州', '梅州', '汕尾', '河源', '阳江', '清远', '东莞', '中山', '潮州', '揭阳', '云浮'],
  '广西': ['南宁', '柳州', '桂林', '梧州', '北海', '防城港', '钦州', '贵港', '玉林', '百色', '贺州', '河池', '来宾', '崇左'],
  '海南': ['海口', '三亚', '三沙', '儋州'],
  '重庆': ['万州区', '涪陵区', '渝中区', '大渡口区', '江北区', '沙坪坝区', '九龙坡区', '南岸区', '北碚区', '綦江区', '大足区', '渝北区', '巴南区', '黔江区', '长寿区'],
  '四川': ['成都', '自贡', '攀枝花', '泸州', '德阳', '绵阳', '广元', '遂宁', '内江', '乐山', '南充', '眉山', '宜宾', '广安', '达州', '雅安', '巴中', '资阳', '阿坝', '甘孜', '凉山'],
  '贵州': ['贵阳', '六盘水', '遵义', '安顺', '毕节', '铜仁', '黔西南', '黔东南', '黔南'],
  '云南': ['昆明', '曲靖', '玉溪', '保山', '昭通', '丽江', '普洱', '临沧', '楚雄', '红河', '文山', '西双版纳', '大理', '德宏', '怒江', '迪庆'],
  '西藏': ['拉萨', '昌都', '山南', '日喀则', '那曲', '阿里', '林芝'],
  '陕西': ['西安', '铜川', '宝鸡', '咸阳', '渭南', '延安', '汉中', '榆林', '安康', '商洛'],
  '甘肃': ['兰州', '嘉峪关', '金昌', '白银', '天水', '武威', '张掖', '平凉', '酒泉', '庆阳', '定西', '陇南', '临夏', '甘南'],
  '青海': ['西宁', '海东', '海北', '黄南', '海南', '果洛', '玉树', '海西'],
  '宁夏': ['银川', '石嘴山', '吴忠', '固原', '中卫'],
  '新疆': ['乌鲁木齐', '克拉玛依', '吐鲁番', '哈密', '昌吉', '博尔塔拉', '巴音郭楞', '阿克苏', '克孜勒苏', '喀什', '和田', '伊犁'],
  '台湾': ['台北', '高雄', '基隆', '台中', '台南', '新竹', '嘉义']
}

const districtMap = {
  '北京': {
    '东城区': ['东城区'],
    '西城区': ['西城区'],
    '朝阳区': ['朝阳区'],
    '海淀区': ['海淀区'],
    '丰台区': ['丰台区'],
    '石景山区': ['石景山区'],
    '通州区': ['通州区'],
    '顺义区': ['顺义区'],
    '昌平区': ['昌平区']
  },
  '上海': {
    '黄浦区': ['黄浦区'],
    '徐汇区': ['徐汇区'],
    '长宁区': ['长宁区'],
    '静安区': ['静安区'],
    '普陀区': ['普陀区'],
    '虹口区': ['虹口区'],
    '杨浦区': ['杨浦区'],
    '闵行区': ['闵行区'],
    '宝山区': ['宝山区'],
    '嘉定区': ['嘉定区'],
    '浦东新区': ['浦东新区']
  },
  '天津': {
    '和平区': ['和平区'],
    '河东区': ['河东区'],
    '河西区': ['河西区'],
    '南开区': ['南开区'],
    '河北区': ['河北区'],
    '红桥区': ['红桥区'],
    '东丽区': ['东丽区'],
    '西青区': ['西青区'],
    '津南区': ['津南区']
  },
  '重庆': {
    '万州区': ['万州区'],
    '涪陵区': ['涪陵区'],
    '渝中区': ['渝中区'],
    '大渡口区': ['大渡口区'],
    '江北区': ['江北区'],
    '沙坪坝区': ['沙坪坝区'],
    '九龙坡区': ['九龙坡区'],
    '南岸区': ['南岸区'],
    '北碚区': ['北碚区'],
    '綦江区': ['綦江区'],
    '大足区': ['大足区'],
    '渝北区': ['渝北区'],
    '巴南区': ['巴南区'],
    '黔江区': ['黔江区'],
    '长寿区': ['长寿区']
  }
}

const formData = ref({
  province: '',
  city: '',
  district: '',
  street: '',
  detail: ''
})

const cities = computed(() => {
  if (!formData.value.province) return []
  return cityMap[formData.value.province] || []
})

const districts = computed(() => {
  if (!formData.value.province || !formData.value.city) return []
  if (districtMap[formData.value.province]?.[formData.value.city]) {
    return districtMap[formData.value.province][formData.value.city]
  }
  return ['市区']
})

const isValid = computed(() => {
  return formData.value.province && formData.value.city && formData.value.district
})

watch(() => props.address, (val) => {
  if (val) {
    formData.value = {
      province: val.province || '',
      city: val.city || '',
      district: val.district || '',
      street: val.street || '',
      detail: val.detail || ''
    }
  }
}, { immediate: true })

const handleProvinceChange = () => {
  formData.value.city = ''
  formData.value.district = ''
}

const handleCityChange = () => {
  formData.value.district = ''
}

const handleClose = () => {
  emit('close')
}

const handleConfirm = () => {
  if (!isValid.value) return
  emit('confirm', { ...formData.value })
}
</script>

<style scoped>
.address-modal {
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
  width: 500px;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #eee;
}

.modal-header h2 {
  margin: 0;
  font-size: 18px;
}

.close-btn {
  width: 30px;
  height: 30px;
  border: none;
  background: none;
  font-size: 24px;
  cursor: pointer;
  color: #999;
}

.el-form {
  padding: 20px;
}

.el-form-item {
  margin-bottom: 15px;
}
</style>
