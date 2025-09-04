<script setup>
import { useRouter } from 'vue-router'

import { getRole, getPermissions, updateRolePermission } from '@/api/user'
import PermissionCheckBox from '@/components/PermissionCheckBox.vue'

const router = useRouter()
const props = defineProps({
  id: String,
})

// 存储数据
const rolePermissions = ref([])
const roleName = ref('')
//获取数据的方法
const loadRole = async () => {
  const { data } = await getRole(props.id)
  if (data.code === 200) {
    rolePermissions.value = data.data.permission_set
    roleName.value = data.data.name
  } else {
    ElMessage.error(data.msg)
    throw new Error(data.msg)
  }
}
loadRole()

const permissions = ref([])
const loadPermissions = async () => {
  const { data } = await getPermissions()
  if (data.code === 200) {
    permissions.value = data.data.list
  } else {
    ElMessage.error(data.msg)
    throw new Error(data.msg)
  }
}
loadPermissions()

// 首先获取子组件里选中的权限id
const checkedIds = [] //双层数组
const handleCheckedIds = (val) => {
  checkedIds.push(val)
}
const onSave = async () => {
  const ids = []
  checkedIds.forEach((item) => {
    ids.push(...item.value)
  })
  const { data } = await updateRolePermission(props.id, { id_list: ids })
  if (data.code === 200) {
    ElMessage.success(data.msg)
    router.push({ name: 'role' })
  } else {
    ElMessage.error(data.msg)
    throw new Error(data.msg)
  }
}
</script>

<template>
  <PermissionCheckBox
    :rolePermissions="rolePermissions"
    :permissions="permissions"
    :roleName="roleName"
    @postCheckedIdsRef="handleCheckedIds"
  />
  <div class="permission-btn">
    <el-button type="primary" @click="onSave">保存</el-button>
    <el-button @click="router.push({ name: 'role' })">返回</el-button>
  </div>
</template>

<style scoped lang="scss">
.permission-btn {
  margin-top: 17px;
}
</style>
