<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'

const router = useRouter()
const make = ref('')
const model = ref('')
const year = ref(new Date().getFullYear())
const plateNumber = ref('')
const vin = ref('')
const error = ref('')
const busy = ref(false)

async function submit() {
  error.value = ''
  busy.value = true
  try {
    await api('/vehicles', {
      method: 'POST',
      body: {
        make: make.value,
        model: model.value,
        year: year.value,
        plate_number: plateNumber.value,
        vin: vin.value,
      },
    })
    router.push('/vehicles')
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <section class="card card-sm">
    <h2>Add Vehicle</h2>
    <form @submit.prevent="submit" class="form-grid">
      <label class="field">
        Make
        <input v-model="make" placeholder="e.g. Honda" required />
      </label>
      <label class="field">
        Model
        <input v-model="model" placeholder="e.g. Civic" required />
      </label>
      <label class="field">
        Year
        <input v-model.number="year" type="number" min="1950" :max="new Date().getFullYear() + 1" required />
      </label>
      <label class="field">
        Plate Number
        <input v-model="plateNumber" placeholder="e.g. LEA-2022" required />
      </label>
      <label class="field">
        VIN (17 characters, no I/O/Q)
        <input v-model="vin" placeholder="e.g. 1HGCM82633A004352" maxlength="17" required />
      </label>
      <button :disabled="busy">{{ busy ? 'Saving...' : 'Add Vehicle' }}</button>
      <p v-if="error" class="alert alert-error">{{ error }}</p>
    </form>
    <p class="card-footer"><RouterLink to="/vehicles">← Back to my vehicles</RouterLink></p>
  </section>
</template>
