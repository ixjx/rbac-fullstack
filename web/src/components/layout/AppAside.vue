<script setup>
import { isCollapse } from './state'
</script>

<template>
  <el-aside>
    <el-scrollbar>
      <el-menu router :collapse="isCollapse">
        <a href="/" class="logo">
          <img src="@/assets/logo.ico" alt="" />
          <h1>CMDB</h1>
        </a>
        <el-menu-item index="/network">
          <el-icon>
            <IEpSetting />
          </el-icon>
          <span>网络管理</span>
        </el-menu-item>
        <el-menu-item index="/host">
          <el-icon>
            <IEpSetting />
          </el-icon>
          <span>主机管理</span>
        </el-menu-item>
        <el-sub-menu index="3">
          <template #title>
            <el-icon>
              <IEpSetting />
            </el-icon>
            <span>用户管理</span>
          </template>
          <el-menu-item index="/user">
            <el-icon>
              <IEpUser />
            </el-icon>
            <span>用户列表</span>
          </el-menu-item>
          <el-menu-item index="/role">
            <el-icon>
              <IEpAvatar />
            </el-icon>
            <span>角色列表</span>
          </el-menu-item>
          <el-menu-item index="/permission">
            <el-icon>
              <IEpLock />
            </el-icon>
            <span>权限列表</span>
          </el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-scrollbar>
  </el-aside>
</template>

<style scoped lang="scss">
.el-aside {
  background-color: rgb(233, 233, 235);
  height: 100vh;
  width: auto;
}

.el-menu {
  background-color: rgb(233, 233, 235);
  border-right: none;
  width: 200px;

  &.el-menu--collapse {
    width: 60px;

    & h1 {
      display: none;
    }
  }
}

.logo {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 60px;
  text-decoration: none;
  color: black;

  img {
    width: 32px;
    height: 32px;
  }
}
</style>
