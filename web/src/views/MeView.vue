<script setup>
import { getMe, changePwd, changeInfo } from '@/api/user'

// 用户信息
const user = ref({
  id: 0,
  username: '',
  phone: '',
  email: '',
  is_active: true,
  is_superuser: false,
  role_id: 0,
})
getMe().then((res) => {
  user.value = res.data.data
})

// 修改密码
const dialogFormVisible = ref(false)
const formLabelWidth = 'auto'

const form = ref({
  password: '',
  newPwd: '',
  newPwd2: '',
})

const formRef = ref(null)

const validatePass2 = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请确认新密码'))
  } else if (value !== form.value.newPwd) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules = ref({
  password: [
    { required: true, message: '请输入原密码', trigger: 'blur' },
    { min: 6, max: 20, message: '长度在 6 到 20' },
  ],
  newPwd: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, max: 20, message: '长度在 6 到 20' },
  ],
  newPwd2: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    { validator: validatePass2, trigger: 'blur' },
  ],
})

const onChangePwd = () => {
  // 重置表单
  formRef.value?.resetFields()
  dialogFormVisible.value = true
}

// 提交表单
const onSubmit = async () => {
  // 表单校验
  await formRef.value?.validate().catch((err) => {
    ElMessage.error('表单校验失败')
    throw err
  })
  const data = { password: form.value.password, new_password: form.value.newPwd2 }
  const res = await changePwd(data)
  if (res.data.code === 200) {
    dialogFormVisible.value = false
    ElMessage.success(`${res.data.msg},请用新密码登录`)
  } else {
    ElMessage.error(res.data.msg)
    throw new Error(res.data.msg)
  }
}

// 修改信息
const dialogFormVisible2 = ref(false)

const rules2 = ref({
  phone: [
    { required: true, message: '请输入手机', trigger: 'blur' },
    { min: 11, max: 11, message: '长度为 11' },
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { min: 1, max: 50, message: '长度在 1 到 50' },
  ],
})
const onChangeInfo = () => {
  dialogFormVisible2.value = true
}
const onSubmit2 = async () => {
  const { data } = await changeInfo({ phone: user.value.phone, email: user.value.email }).finally(
    () => (dialogFormVisible2.value = false),
  )
  if (data.code === 200) {
    ElMessage.success(data.msg)
  }
}
</script>

<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <h3>个人中心</h3>
      </div>
    </template>
    <el-table :data="[user]" style="width: 100%" table-layout="auto">
      <el-table-column prop="id" label="id" align="center" />
      <el-table-column prop="username" label="用户名" align="center" />
      <el-table-column prop="phone" label="手机" align="center" />
      <el-table-column prop="email" label="邮箱" align="center" />
      <el-table-column prop="is_superuser" label="超级管理员" align="center" />
      <el-table-column label="角色" align="center"
        ><template #default="{ row }">
          <el-tag v-if="row.role && 'name' in row.role">
            <!-- 异步加载,这里要判断一下嵌套的角色名称 -->
            {{ row.role.name }}
          </el-tag>
          <el-tag v-else type="info">未分配角色</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" align="center">
        <el-button type="primary" @click="onChangeInfo">修改信息</el-button>
        <el-button type="danger" @click="onChangePwd">修改密码</el-button>
      </el-table-column>
    </el-table>
  </el-card>

  <!-- 修改密码对话框 -->
  <el-dialog v-model="dialogFormVisible" title="修改密码" width="500">
    <el-form
      :model="form"
      :rules="rules"
      ref="formRef"
      :label-width="formLabelWidth"
      @keyup.enter="onSubmit"
    >
      <el-form-item label="原密码" prop="password">
        <el-input v-model="form.password" type="password" autocomplete="off" show-password />
      </el-form-item>
      <el-form-item label="新密码" prop="newPwd">
        <el-input v-model="form.newPwd" type="password" autocomplete="off" show-password />
      </el-form-item>
      <el-form-item label="新密码" prop="newPwd2">
        <el-input v-model="form.newPwd2" type="password" autocomplete="off" show-password />
      </el-form-item>
    </el-form>
    <template #footer>
      <div class="dialog-footer">
        <el-button @click="dialogFormVisible = false">取消</el-button>
        <el-button type="primary" @click="onSubmit">确定</el-button>
      </div>
    </template>
  </el-dialog>

  <!-- 修改信息对话框 -->
  <el-dialog v-model="dialogFormVisible2" title="修改信息" width="500">
    <el-form :model="user" :rules="rules2" :label-width="formLabelWidth" @keyup.enter="onSubmit2">
      <el-form-item label="用户名">
        <el-input v-model="user.username" autocomplete="off" disabled />
      </el-form-item>
      <el-form-item label="手机" prop="phone">
        <el-input v-model="user.phone" autocomplete="off" />
      </el-form-item>
      <el-form-item label="邮箱" prop="email">
        <el-input v-model="user.email" autocomplete="off" />
      </el-form-item>
    </el-form>
    <template #footer>
      <div class="dialog-footer">
        <el-button @click="dialogFormVisible2 = false">取消</el-button>
        <el-button type="primary" @click="onSubmit2">确定</el-button>
      </div>
    </template>
  </el-dialog>
</template>

<style scoped lang="scss">
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.el-table {
  margin-bottom: 17px;
}
</style>
