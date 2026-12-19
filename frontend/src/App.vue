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
  <nav style="display:flex;gap:1rem;padding:1rem;border-bottom:1px solid #ccc">
    <strong>AutoPassport</strong>
    <template v-if="auth.user">
      <RouterLink to="/vehicles">My vehicles</RouterLink>
      <RouterLink to="/vehicles/new">Add vehicle</RouterLink>
      <RouterLink v-if="auth.user.role === 'admin'" to="/admin/logs">Admin</RouterLink>
      <RouterLink to="/change-password">Change password</RouterLink>
      <span style="margin-left:auto">{{ auth.user.full_name }} ({{ auth.user.role }})</span>
      <button @click="onLogout">Logout</button>
    </template>
    <template v-else>
      <RouterLink to="/login">Login</RouterLink>
      <RouterLink to="/register">Register</RouterLink>
    </template>
  </nav>
  <main style="padding:1rem"><RouterView /></main>
</template>