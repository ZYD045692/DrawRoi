<template>
  <div class="navbar-auth">
    <UserAvatar />
  </div>
</template>

<script setup lang="ts">
import UserAvatar from './UserAvatar.vue'
</script>

<style scoped>
.navbar-auth {
  display: flex;
  align-items: center;
  white-space: nowrap;
  overflow: hidden;
  margin-right: 10px;
}
</style>
