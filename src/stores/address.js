import { defineStore } from 'pinia'
import { ref } from 'vue'
import { addressApi, personApi, blessingApi } from '@/api'

export const useAddressStore = defineStore('address', () => {
  const addresses = ref([])
  const currentAddress = ref(null)
  const persons = ref([])
  const blessings = ref([])

  const loadAddresses = async () => {
    const res = await addressApi.list()
    addresses.value = res.data
  }

  const loadAllAddresses = async () => {
    const res = await addressApi.listPublic()
    addresses.value = res.data
  }

  const createAddress = async (data) => {
    const res = await addressApi.create(data)
    addresses.value.unshift(res.data)
    return res.data
  }

  const updateAddress = async (id, data) => {
    const res = await addressApi.update(id, data)
    const index = addresses.value.findIndex(a => a.id === id)
    if (index !== -1) {
      addresses.value[index] = res.data
    }
    return res.data
  }

  const deleteAddress = async (id) => {
    await addressApi.delete(id)
    addresses.value = addresses.value.filter(a => a.id !== id)
  }

  const loadAddressDetail = async (id) => {
    const res = await addressApi.get(id)
    currentAddress.value = res.data
  }

  const loadPersons = async (addressId) => {
    const res = await personApi.list(addressId)
    persons.value = res.data
  }

  const createPerson = async (addressId, data) => {
    const res = await personApi.create(addressId, data)
    persons.value.unshift(res.data)
    return res.data
  }

  const deletePerson = async (id) => {
    await personApi.delete(id)
    persons.value = persons.value.filter(p => p.id !== id)
  }

  const loadBlessings = async (personId) => {
    const res = await blessingApi.list(personId)
    blessings.value = res.data
  }

  const createBlessing = async (personId, data) => {
    const res = await blessingApi.create(personId, data)
    blessings.value.unshift(res.data)
    return res.data
  }

  const toggleLike = async (id) => {
    const res = await blessingApi.like(id)
    const blessing = blessings.value.find(b => b.id === id)
    if (blessing) {
      blessing.is_liked = res.data.liked
      blessing.like_count += res.data.liked ? 1 : -1
    }
  }

  const createReply = async (blessingId, data) => {
    const res = await blessingApi.createReply(blessingId, data)
    const blessing = blessings.value.find(b => b.id === blessingId)
    if (blessing) {
      blessing.reply_count += 1
    }
    return res.data
  }

  const loadReplies = async (blessingId) => {
    const res = await blessingApi.listReplies(blessingId)
    return res.data
  }

  return {
    addresses,
    currentAddress,
    persons,
    blessings,
    loadAddresses,
    loadAllAddresses,
    createAddress,
    updateAddress,
    deleteAddress,
    loadAddressDetail,
    loadPersons,
    createPerson,
    deletePerson,
    loadBlessings,
    createBlessing,
    toggleLike,
    createReply,
    loadReplies
  }
})
