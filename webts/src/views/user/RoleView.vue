<script setup lang="ts">
import type { FormInstance, FormRules } from 'element-plus'
import type { EpPropMergeType } from 'element-plus/es/utils/vue/props/types'
import { Search } from '@element-plus/icons-vue'

import { getRoles, createRole, deleteRole, getRole, updateRole } from '@/api/user'
import type { RoleOut } from '@/api/user'
import router from '@/router'

// 拿到角色数据
const roles = ref([] as RoleOut[])
const pagination = ref({
  page: 1, // 当前页
  pageSize: 10, // 每页条数
})
const skip = computed(() => (pagination.value.page - 1) * pagination.value.pageSize)
const total = ref(0)

const getRoleData = async () => {
  const { data } = await getRoles({
    skip: skip.value,
    limit: pagination.value.pageSize,
  })
  if (data.code === 200) {
    roles.value = data.data.list
    total.value = data.data.total
  } else {
    ElMessage.error(data.msg)
    throw new Error(data.msg)
  }
}
getRoleData()

// tag样式
const tagTypes = ['primary', 'success', 'info', 'warning', 'danger']

// 搜索
const search = ref('')
const filterTableData = computed(() =>
  roles.value.filter(
    (data) => !search.value || data.name.toLowerCase().includes(search.value.toLowerCase()),
  ),
)

// 对话框
const dialogFormVisible = ref(false)
const formLabelWidth = 'auto'

const form = ref({
  id: 0,
  name: '',
})
const rules = ref<FormRules>({
  name: [
    { required: true, message: '请输入角色名称', trigger: 'blur' },
    { max: 50, message: '最大长度 50' },
  ],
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
    const { data } = await getRole(id)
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
    const { data } = await createRole(form.value).finally(() => (dialogFormVisible.value = false))
    if (data.code === 200) {
      ElMessage.success(text.value + data.msg)
      // 成功后再次获取数据
      getRoleData()
    } else {
      ElMessage.error(data.msg)
      throw new Error(data.msg)
    }
  } else {
    //编辑
    const { data } = await updateRole(form.value).finally(() => (dialogFormVisible.value = false))
    if (data.code === 200) {
      ElMessage.success(text.value + data.msg)
      // 获取数据
      getRoleData()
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
  const { data } = await deleteRole(id)
  if (data.code === 200) {
    ElMessage.success('删除成功')
    // 删除成功后再次获取数据
    getRoleData()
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
        <el-button type="primary" @click="onInit()">创建角色</el-button>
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
      <el-table-column prop="name" label="角色名称" align="center" />
      <el-table-column label="权限列表" align="center">
        <template #default="{ row }">
          <el-tag
            v-for="(item, index) in row.permission_set"
            :key="item.id"
            :type="
              tagTypes[index % tagTypes.length] as EpPropMergeType<
                StringConstructor,
                'primary',
                unknown
              >
            "
            >{{ item.name }}</el-tag
          >
        </template>
      </el-table-column>
      <el-table-column label="操作" align="center">
        <template #default="{ row }">
          <el-button type="primary" @click="onInit(row.id)" :disabled="row.id <= 5">编辑</el-button>
          <el-button @click="router.push({ name: 'role-alloc-permission', params: { id: row.id } })"
            >分配权限</el-button
          >
          <el-button type="danger" @click="onDelete(row.id)" :disabled="row.id <= 5"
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
          getRoleData()
        }
      "
      @current-change="
        (page) => {
          pagination.page = page
          getRoleData()
        }
      "
    />
  </el-card>

  <!-- 创建/编辑对话框组件 -->
  <el-dialog v-model="dialogFormVisible" :title="`${text}角色`" width="500">
    <el-form :model="form" :rules="rules" ref="formRef">
      <el-form-item label="角色名称" :label-width="formLabelWidth" prop="name">
        <el-input v-model="form.name" autocomplete="off" />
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
.el-tag {
  margin-left: 10px;
}
.el-input {
  margin-left: 10px;
}
</style>
