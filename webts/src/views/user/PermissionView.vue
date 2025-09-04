<script setup lang="ts">
import type { FormInstance, FormRules } from 'element-plus'
import { Search } from '@element-plus/icons-vue'

import {
  getPermissions,
  createPermission,
  deletePermission,
  getPermission,
  updatePermission,
} from '@/api/user'
import type { PermissionOut } from '@/api/user'

// 拿到权限数据
const permissions = ref([] as PermissionOut[])
const pagination = ref({
  page: 1, // 当前页
  pageSize: 10, // 每页条数
})
const skip = computed(() => (pagination.value.page - 1) * pagination.value.pageSize)
const total = ref(0)

const getPermissionData = async () => {
  const { data } = await getPermissions({
    skip: skip.value,
    limit: pagination.value.pageSize,
  })
  if (data.code === 200) {
    permissions.value = data.data.list
    total.value = data.data.total
  } else {
    ElMessage.error(data.msg)
    throw new Error(data.msg)
  }
}
getPermissionData()

// 搜索
const search = ref('')
const filterTableData = computed(() =>
  permissions.value.filter(
    (data) => !search.value || data.url.toLowerCase().includes(search.value.toLowerCase()),
  ),
)

// 对话框
const dialogFormVisible = ref(false)
const formLabelWidth = 'auto'

const form = ref({
  id: 0,
  name: '',
  url: '',
})
const rules = ref<FormRules>({
  name: [
    { required: true, message: '请输入权限名称', trigger: 'blur' },
    { max: 50, message: '最大长度 50' },
  ],
  url: [{ required: true, message: '请输入权限URL', trigger: 'blur' }, { max: 200 }],
})
const formRef = ref<FormInstance>()

const isCreated = ref(true)
const text = ref('')
const onInit = async (id = 0) => {
  // 重置表单
  formRef.value?.resetFields()
  dialogFormVisible.value = true
  if (id) {
    isCreated.value = false
    text.value = '编辑'
    const { data } = await getPermission(id)
    if (data.code === 200) {
      form.value = data.data
    }
  } else {
    isCreated.value = true
    text.value = '创建'
  }
}

const onSubmit = async () => {
  // 表单校验
  await formRef.value?.validate().catch((err) => {
    ElMessage.error('表单校验失败')
    throw err
  })
  if (isCreated.value) {
    const { data } = await createPermission(form.value).finally(
      () => (dialogFormVisible.value = false),
    )
    if (data.code === 200) {
      ElMessage.success(text.value + data.msg)
      // 成功后再次获取数据
      getPermissionData()
    } else {
      ElMessage.error(data.msg)
      throw new Error(data.msg)
    }
  } else {
    //编辑
    const { data } = await updatePermission(form.value).finally(
      () => (dialogFormVisible.value = false),
    )
    if (data.code === 200) {
      ElMessage.success(text.value + data.msg)
      // 获取数据
      getPermissionData()
    } else {
      ElMessage.error(data.msg)
      throw new Error(data.msg)
    }
  }
}

const onDelete = async (id: number) => {
  await ElMessageBox.confirm('确定删除?', '删除确认', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  }).catch(() => {
    return new Promise(() => {})
  })
  const { data } = await deletePermission(id)
  if (data.code === 200) {
    ElMessage.success('删除成功')
    // 删除成功后再次获取数据
    getPermissionData()
  } else {
    ElMessage.error(data.msg)
    throw new Error(data.msg)
  }
}
</script>

<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <el-button type="primary" @click="onInit()">创建权限</el-button>
        <el-input
          v-model="search"
          placeholder="搜索"
          :prefix-icon="Search"
          clearable
          style="width: auto"
        />
      </div>
    </template>
    <el-table :data="filterTableData" border stripe style="width: 100%" table-layout="auto">
      <el-table-column prop="id" label="id" align="center" />
      <el-table-column prop="name" label="权限名称" align="center" />
      <el-table-column prop="url" label="权限URL" align="center" />
      <el-table-column label="操作" align="center">
        <template #default="{ row }">
          <el-button type="primary" @click="onInit(row.id)" :disabled="row.id <= 6">编辑</el-button>
          <el-button type="danger" @click="onDelete(row.id)" :disabled="row.id <= 6"
            >删除</el-button
          >
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页组件 -->
    <el-pagination
      v-model:current-page="pagination.page"
      v-model:page-size="pagination.pageSize"
      :page-sizes="[10, 50, 100]"
      background
      layout="total, sizes, prev, pager, next, jumper"
      :total="total"
      @size-change="
        (pageSize) => {
          pagination.pageSize = pageSize
          getPermissionData()
        }
      "
      @current-change="
        (page) => {
          pagination.page = page
          getPermissionData()
        }
      "
    />
  </el-card>

  <!-- 创建/编辑对话框组件 -->
  <el-dialog v-model="dialogFormVisible" :title="`${text}权限`" width="500">
    <el-form :model="form" :rules="rules" ref="formRef">
      <el-form-item label="权限名称" :label-width="formLabelWidth" prop="name">
        <el-input v-model="form.name" autocomplete="off" />
      </el-form-item>
      <el-form-item label="权限URL" :label-width="formLabelWidth" prop="url">
        <el-input v-model="form.url" autocomplete="off" />
      </el-form-item>
    </el-form>
    <template #footer>
      <div class="dialog-footer">
        <el-button @click="dialogFormVisible = false">取消</el-button>
        <el-button type="primary" @click="onSubmit">确定</el-button>
      </div>
    </template>
  </el-dialog>
</template>

<style scoped lang="scss">
.card-header {
  display: flex;
  justify-content: left;
  align-items: center;
}
.el-table {
  margin-top: 17px;
  margin-bottom: 17px;
}
.el-input {
  margin-left: 10px;
}
</style>
