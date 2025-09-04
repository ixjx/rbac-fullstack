<script setup lang="ts">
import type { FormInstance, FormRules } from 'element-plus'
import { useRouter, useRoute } from 'vue-router'

import { login } from '@/api/login'
import { useTokenStore } from '@/stores/token'

const router = useRouter()
const route = useRoute()

const form = ref({
  username: 'admin',
  password: '******',
})
const formRef = ref<FormInstance>()

const isLoading = ref(false)

const onSubmit = async () => {
  isLoading.value = true
  // 表单校验
  await formRef.value?.validate().catch((err) => {
    ElMessage.error('表单校验失败')
    isLoading.value = false
    throw err
  })
  // 正常登录
  const res = await login(form.value).catch((err) => {
    // 执行没有中断，res为undefined
    ElMessage.error('账号/密码有误')
    isLoading.value = false
    throw err
  })
  isLoading.value = false
  // 保存token
  const store = useTokenStore()
  store.setToken(res.data.access_token)

  ElMessage.success('登录成功')
  router.push((route.query.redirect as string) || '/')
}

//定义表单校验规则
const rules = ref<FormRules>({
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '长度在 3 到 50 个字符', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '长度在 6 到 20' },
  ],
})
</script>

<template>
  <div class="login">
    <el-form
      :model="form"
      :rules="rules"
      ref="formRef"
      label-width="120px"
      label-position="top"
      size="large"
    >
      <h2>登录</h2>
      <el-form-item label="用户名" prop="username">
        <el-input v-model="form.username" placeholder="请输入用户名" />
      </el-form-item>
      <el-form-item label="密码" prop="password">
        <el-input v-model="form.password" type="password" />
      </el-form-item>

      <el-form-item>
        <el-button type="primary" @click="onSubmit" :loading="isLoading">登录</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<style scoped lang="scss">
.login {
  background-color: #ddd;
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;

  .el-form {
    width: 300px;
    background-color: #fff;
    padding: 30px;
    border-radius: 10px;

    h2 {
      display: flex;
      justify-content: center;
    }

    .el-form-item {
      margin-bottom: 17px;
    }

    .el-button {
      width: 100%;
      margin-top: 30px;
    }
  }
}
</style>
