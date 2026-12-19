<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'

const router = useRouter()
const form = ref({ full_name: '', email: '', password: '', phone: '' })
const error = ref('')
const busy = ref(false)

async function submit() {
  error.value = ''
  busy.value = true
  try {
    await api('/auth/register', { method: 'POST', body: form.value })
    router.push('/login')
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <h2>Register</h2>
  <form @submit.prevent="submit" style="display:grid;gap:.75rem;max-width:320px">
    <input v-model="form.full_name" placeholder="Full name" required />
    <input v-model="form.email" type="email" placeholder="Email" required />
    <input v-model="form.password" type="password" placeholder="Password (8+ characters)" required />
    <input v-model="form.phone" placeholder="Phone, e.g. 03001234567" required />
    <button :disabled="busy">{{ busy ? 'Creating...' : 'Register' }}</button>
    <p v-if="error" style="color:#b00020">{{ error }}</p>
  </form>
  <p>Already registered? <RouterLink to="/login">Login</RouterLink></p>
</template>