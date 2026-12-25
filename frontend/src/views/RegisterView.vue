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
  <section class="card card-sm">
    <h2>Create Account</h2>
    <form @submit.prevent="submit" class="form-grid">
      <label class="field">
        Full Name
        <input v-model="form.full_name" placeholder="Ali Khan" required />
      </label>
      <label class="field">
        Email
        <input v-model="form.email" type="email" placeholder="you@example.com" required />
      </label>
      <label class="field">
        Password
        <input v-model="form.password" type="password" placeholder="8+ characters" required />
      </label>
      <label class="field">
        Phone
        <input v-model="form.phone" placeholder="03001234567" required />
      </label>
      <button :disabled="busy">{{ busy ? 'Creating...' : 'Register' }}</button>
      <p v-if="error" class="alert alert-error">{{ error }}</p>
    </form>
    <p class="card-footer">Already registered? <RouterLink to="/login">Login</RouterLink></p>
  </section>
</template>
