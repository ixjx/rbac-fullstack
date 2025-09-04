<script setup>
import { Search } from '@element-plus/icons-vue'

import {
  getUsers,
  getUser,
  createUser,
  deleteUser,
  updateUser,
  updateUserActive,
  getRoles,
} from '@/api/user'
import { timeFormatter } from '@/utils/time'
import { ref } from 'vue'

// 拿到用户数据
const users = ref([])
const pagination = ref({
  page: 1, // 当前页
  pageSize: 20, // 每页条数
})
const skip = computed(() => (pagination.value.page - 1) * pagination.value.pageSize)
const total = ref(0)

const getUserData = async () => {
  const { data } = await getUsers({
    skip: skip.value,
    limit: pagination.value.pageSize,
  })
  if (data.code === 200) {
    users.value = data.data.list
    total.value = data.data.total
  } else {
    ElMessage.error(data.msg)
    throw new Error(data.msg)
  }
}
getUserData()

const roles = ref([])
const getRoleData = async () => {
  const { data } = await getRoles()
  if (data.code === 200) {
    roles.value = data.data.list
  }
}
getRoleData()

// tag样式
const getRoleTagType = (roleName) => {
  if (roleName.includes('管理员')) return 'primary'
  if (roleName.includes('网络组')) return 'success'
  if (roleName.includes('主机组')) return 'danger'
  return 'info'
}

// 搜索
const search = ref('')
const filterTableData = computed(() =>
  users.value.filter(
    (data) =>
      !search.value ||
      data.username?.toLowerCase().includes(search.value.toLowerCase()) ||
      data.phone?.toLowerCase().includes(search.value.toLowerCase()),
  ),
)

// 对话框
const dialogFormVisible = ref(false)
const formLabelWidth = 'auto'

const form = ref({
  id: 0,
  username: '',
  password: '',
  phone: '',
  email: '',
  role_id: 1,
})
const rules = ref({
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { max: 50, message: '最大长度 50' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '长度在 6 到 20' },
  ],
  phone: [
    { required: false, message: '请输入手机号', trigger: 'blur' },
    { max: 11, message: '长度为 11' },
  ],
  email: [
    { required: false, message: '请输入邮箱', trigger: 'blur' },
    { max: 50, message: '最大长度 50' },
  ],
  role_id: [{ required: true, message: '请选择角色', trigger: 'blur' }],
})
const formRef = ref(null)

const isCreated = ref(true)
const text = ref('')
const onInit = async (id = 0) => {
  // 重置表单
  formRef.value?.resetFields()
  dialogFormVisible.value = true
  if (id) {
    isCreated.value = false
    text.value = '编辑'
    const { data } = await getUser(id)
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
    const { data } = await createUser(form.value).finally(() => (dialogFormVisible.value = false))
    if (data.code === 200) {
      ElMessage.success(text.value + data.msg)
      // 成功后再次获取数据
      getUserData()
    } else {
      ElMessage.error(data.msg)
      throw new Error(data.msg)
    }
  } else {
    //编辑
    const { data } = await updateUser(form.value).finally(() => (dialogFormVisible.value = false))
    if (data.code === 200) {
      ElMessage.success(text.value + data.msg)
      // 获取数据
      getUserData()
    } else {
      ElMessage.error(data.msg)
      throw new Error(data.msg)
    }
  }
}

const onDelete = async (id) => {
  await ElMessageBox.confirm('确定删除?', '删除确认', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  }).catch(() => {
    return new Promise(() => {})
  })
  const { data } = await deleteUser(id)
  if (data.code === 200) {
    ElMessage.success('删除成功')
    // 删除成功后再次获取数据
    getUserData()
  } else {
    ElMessage.error(data.msg)
    throw new Error(data.msg)
  }
}

// 状态变化
const onChange = async (val, id) => {
  const { data } = await updateUserActive(id, { is_active: val })
  if (data.code === 200) {
    val ? ElMessage.success('启用' + data.msg) : ElMessage.success('禁用' + data.msg)
  }
}
</script>

<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <el-button type="primary" @click="onInit()">创建用户</el-button>
        <el-input
          v-model="search"
          placeholder="搜索"
          :prefix-icon="Search"
          clearable
          style="width: auto"
        />
      </div>
    </template>
    <el-table
      :data="filterTableData"
      border
      stripe
      style="width: 100%"
      table-layout="auto"
      :formatter="timeFormatter"
    >
      <el-table-column prop="id" label="id" align="center" />
      <el-table-column prop="username" label="用户名" align="center" />
      <el-table-column prop="phone" label="手机" align="center" />
      <el-table-column prop="email" label="邮箱" align="center" />
      <el-table-column label="状态" align="center">
        <template #default="{ row }">
          <el-switch
            v-model="row.is_active"
            size="large"
            inline-prompt
            active-text="启用"
            inactive-text="禁用"
            @change="onChange($event, row.id)"
            :disabled="row.id <= 1"
            style="--el-switch-on-color: #13ce66; --el-switch-off-color: #ff4949"
          />
        </template>
      </el-table-column>
      <el-table-column label="角色" align="center">
        <template #default="{ row }">
          <el-tag v-if="row.role && 'name' in row.role" :type="getRoleTagType(row.role.name)">
            <!-- 异步加载,这里要判断一下嵌套的角色名称 -->
            {{ row.role.name }}
          </el-tag>
          <el-tag v-else type="info">未分配角色</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="上次登录时间" align="center" :formatter="timeFormatter">
        <template #default="{ row }">{{ row.last_login || '未登录' }} </template>
      </el-table-column>
      <el-table-column label="操作" align="center">
        <template #default="{ row }">
          <el-button type="primary" @click="onInit(row.id)" :disabled="row.id <= 1">编辑</el-button>
          <el-button type="danger" @click="onDelete(row.id)" :disabled="row.id <= 1"
            >删除</el-button
          >
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页组件 -->
    <el-pagination
      v-model:current-page="pagination.page"
      v-model:page-size="pagination.pageSize"
      :page-sizes="[20, 50, 100]"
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
  <el-dialog v-model="dialogFormVisible" :title="`${text}用户`" width="500" @keyup.enter="onSubmit">
    <el-form
      :model="form"
      :rules="isCreated ? rules : {}"
      ref="formRef"
      :label-width="formLabelWidth"
    >
      <el-form-item label="用户名" prop="username">
        <el-input v-model="form.username" autocomplete="off" :disabled="!isCreated" />
      </el-form-item>
      <el-form-item v-show="isCreated" label="密码" prop="password">
        <el-input v-model="form.password" autocomplete="off" type="password" show-password />
      </el-form-item>
      <el-form-item label="手机" prop="phone">
        <el-input v-model="form.phone" autocomplete="off" />
      </el-form-item>
      <el-form-item label="邮箱" prop="email">
        <el-input v-model="form.email" autocomplete="off" />
      </el-form-item>
      <el-form-item label="角色" prop="role_id">
        <el-select v-model="form.role_id" placeholder="选择角色">
          <el-option v-for="item in roles" :key="item.id" :label="item.name" :value="item.id" />
        </el-select>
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
.el-select {
  margin-left: 10px;
}
</style>
