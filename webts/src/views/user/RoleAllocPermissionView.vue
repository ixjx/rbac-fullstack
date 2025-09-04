<script setup lang="ts">
import { useRouter } from 'vue-router'

import { getRole, getPermissions, updateRolePermission } from '@/api/user'
import type { PermissionOut } from '@/api/user'
import PermissionCheckBox from '@/components/PermissionCheckBox.vue'

const router = useRouter()
const props = defineProps<{ id: string }>()

// 存储数据
const rolePermissions = ref([] as PermissionOut[])
const roleName = ref('')
//获取数据的方法
const loadRole = async () => {
  const { data } = await getRole(Number(props.id))
  if (data.code === 200) {
    rolePermissions.value = data.data.permission_set
    roleName.value = data.data.name
  } else {
    ElMessage.error(data.msg)
    throw new Error(data.msg)
  }
}
loadRole()

const permissions = ref([] as PermissionOut[])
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
const checkedIds = [] as Ref<number[]>[] //双层数组
const handleCheckedIds = (val: Ref<number[]>) => {
  checkedIds.push(val)
}
const onSave = async () => {
  const ids: number[] = []
  checkedIds.forEach((item) => {
    ids.push(...item.value)
  })
  const { data } = await updateRolePermission(Number(props.id), { id_list: ids })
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
