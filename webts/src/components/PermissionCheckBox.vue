<script setup lang="ts">
import type { CheckboxValueType } from 'element-plus'

import type { PermissionOut } from '@/api/user'

// 接收父组件传来的数据
const props = defineProps<{
  rolePermissions: PermissionOut[]
  permissions: PermissionOut[]
  roleName: string
}>()

// 声明触发的事件
const emit = defineEmits<{
  (e: 'postCheckedIdsRef', val: Ref<number[]>): void
}>()

// 多选框组件  初始化数据
const checkedIds = ref([] as number[]) // 选中的权限id，因为异步，要用watch才能拿到数据
watch(
  () => props.rolePermissions, // 侦听源
  (newVal) => {
    checkedIds.value = newVal.map((item) => item.id)
  },
  { immediate: true },
)
const allIds = computed(() => props.permissions.map((item) => item.id))
// 是否全选初始值
const isCheckAll = ref(false)
// 半选状态的初始值
const isIndeterminate = ref(
  checkedIds.value.length > 0 && checkedIds.value.length < allIds.value.length,
)
// 是否全选的点击事件
const handleCheckAllChange = (val: CheckboxValueType) => {
  checkedIds.value = val ? allIds.value : []
  isIndeterminate.value = false
}
// 单选的点击事件
const handleCheckedChange = (value: CheckboxValueType[]) => {
  const checkedCount = value.length
  isCheckAll.value = checkedCount === allIds.value.length
  isIndeterminate.value = checkedCount > 0 && checkedCount < allIds.value.length
}

// 子组件向父组件传递数据
emit('postCheckedIdsRef', checkedIds)
</script>

<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <h3>{{ props.roleName }}</h3>
        <el-checkbox
          v-model="isCheckAll"
          :indeterminate="isIndeterminate"
          @change="handleCheckAllChange"
        >
          所有权限
        </el-checkbox>
      </div>
    </template>
    <el-checkbox-group v-model="checkedIds" @change="handleCheckedChange">
      <el-row>
        <el-col :span="8" v-for="item in permissions" :key="item.id">
          <el-checkbox :label="item.id" :value="item.id">
            {{ item.name }} - {{ item.url }}
          </el-checkbox>
        </el-col>
      </el-row>
    </el-checkbox-group>
  </el-card>
</template>

<style scoped lang="scss">
.card-header {
  display: flex;
  justify-content: left;
  align-items: center;
  h3 {
    margin-right: 17px;
  }
}
</style>
