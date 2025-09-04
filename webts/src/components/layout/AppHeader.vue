<script setup lang="ts">
import { useRouter } from 'vue-router'

import { useTokenStore } from '@/stores/token'
import { isCollapse } from './state'
import { getMe } from '@/api/user'

const router = useRouter() //不能在回调中调用

// 用户信息
const username = ref('')
getMe().then((res) => {
  username.value = res.data.data.username
})

// 退出登录
const onLogout = async () => {
  // 1.询问，确认
  await ElMessageBox.confirm('确认退出?', '退出确认', {
    confirmButtonText: '确认',
    cancelButtonText: '取消',
    type: 'warning',
  }).catch(() => {
    // 返回一个pending状态的promise，阻止往下执行
    return new Promise(() => {})
  })
  // 2. 退出登录，清空token，跳转
  const store = useTokenStore()
  store.setToken('')
  ElMessage.success('已退出')
  router.push({ name: 'login' })
}
</script>

<template>
  <el-header>
    <!-- 图标 -->
    <el-icon :size="30" @click="isCollapse = !isCollapse">
      <IEpExpand v-show="isCollapse" />
      <IEpFold v-show="!isCollapse" />
    </el-icon>

    <!-- 面包屑 -->
    <el-breadcrumb separator="/">
      <el-breadcrumb-item
        v-for="(item, index) in $route.matched"
        :key="index"
        :to="{ path: item.path }"
        >{{ item.meta.title }}</el-breadcrumb-item
      >
    </el-breadcrumb>

    <!-- 下拉菜单 -->
    <el-dropdown>
      <span class="el-dropdown-link">
        <el-avatar :size="32" src="./src/assets/avatar.png" />
        <el-icon class="el-icon--right">
          <i-ep-arrow-down />
        </el-icon>
      </span>
      <template #dropdown>
        <el-dropdown-menu>
          <el-dropdown-item @click="router.push({ name: 'me' })">{{ username }}</el-dropdown-item>
          <el-dropdown-item divided @click="onLogout">退出</el-dropdown-item>
        </el-dropdown-menu>
      </template>
    </el-dropdown>
  </el-header>
</template>

<style scoped lang="scss">
.el-header {
  display: flex;
  align-items: center;
  background-color: rgb(222, 223, 224);

  .el-icon {
    margin-right: 17px;
  }
}

.el-dropdown {
  margin-left: auto;

  .el-dropdown-link {
    display: flex;
    justify-content: center;
    align-items: center;
  }
}
</style>
