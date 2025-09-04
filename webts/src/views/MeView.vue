<script setup lang="ts">
import type { FormRules, FormInstance } from 'element-plus'

import { getMe, changePwd } from '@/api/user'
import { timeFormatter } from '@/utils/time'

// 用户信息
const user = ref()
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

const formRef = ref<FormInstance>()

const validatePass2 = (rule: any, value: any, callback: any) => {
  if (value === '') {
    callback(new Error('请确认新密码'))
  } else if (value !== form.value.newPwd) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules = ref<FormRules>({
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

const handleChangePwd = () => {
  // 重置表单
  formRef.value?.resetFields()
  dialogFormVisible.value = true
}

// 提交表单
const handleSubmit = async () => {
  // 表单校验
  await formRef.value?.validate().catch((err) => {
    ElMessage.error('表单校验失败')
    throw err
  })
  const data = { password: form.value.password, new_password: form.value.newPwd2 }
  const res = await changePwd(data).finally(() => (dialogFormVisible.value = false))
  if (res.data.code === 200) {
    ElMessage.success(`${res.data.msg},请用新密码登录`)
  } else {
    ElMessage.error(res.data.msg)
    throw new Error(res.data.msg)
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
      <el-table-column
        prop="last_login"
        label="上次登录时间"
        :formatter="timeFormatter"
        align="center"
      />
      <el-table-column prop="role.name" label="角色" align="center" />
      <el-table-column label="操作" align="center">
        <el-button type="danger" @click="onChangePwd">修改密码</el-button>
      </el-table-column>
    </el-table>
  </el-card>

  <!-- 修改密码对话框 -->
  <el-dialog v-model="dialogFormVisible" title="修改密码" width="500">
    <el-form :model="form" :rules="rules" ref="formRef">
      <el-form-item label="原密码" :label-width="formLabelWidth" prop="password">
        <el-input v-model="form.password" type="password" autocomplete="off" show-password />
      </el-form-item>
      <el-form-item label="新密码" :label-width="formLabelWidth" prop="newPwd">
        <el-input v-model="form.newPwd" type="password" autocomplete="off" show-password />
      </el-form-item>
      <el-form-item label="新密码" :label-width="formLabelWidth" prop="newPwd2">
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
