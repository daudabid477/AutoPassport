<script setup>
import { useRouter } from 'vue-router'
import { auth, logout } from './auth'

const router = useRouter()
async function onLogout() {
  await logout()
  router.push('/login')
}
</script>

<template>
  <nav class="navbar">
    <span class="brand">AutoPassport</span>
    <template v-if="auth.user">
      <RouterLink class="nav-link" to="/vehicles">My Vehicles</RouterLink>
      <RouterLink class="nav-link" to="/vehicles/new">Add Vehicle</RouterLink>
      <RouterLink v-if="auth.user.role === 'admin'" class="nav-link" to="/admin/logs">Admin</RouterLink>
      <RouterLink class="nav-link" to="/change-password">Change Password</RouterLink>
      <div class="nav-right">
        <span class="user-label">
          {{ auth.user.full_name }}
          <span :class="['badge', auth.user.role === 'admin' ? 'badge-admin' : 'badge-user']">
            {{ auth.user.role }}
          </span>
        </span>
        <button class="btn-secondary btn-sm" @click="onLogout">Logout</button>
      </div>
    </template>
    <template v-else>
      <RouterLink class="nav-link" to="/login">Login</RouterLink>
      <RouterLink class="nav-link" to="/register">Register</RouterLink>
    </template>
  </nav>
  <main class="container"><RouterView /></main>
</template>
