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
  <h2>Add Vehicle</h2>
  <form @submit.prevent="submit" style="display:grid;gap:.75rem;max-width:360px">
    <input v-model="make" placeholder="Make (e.g. Honda)" required />
    <input v-model="model" placeholder="Model (e.g. Civic)" required />
    <input v-model.number="year" type="number" min="1950" :max="new Date().getFullYear() + 1" placeholder="Year" required />
    <input v-model="plateNumber" placeholder="Plate number (e.g. LEA-2022)" required />
    <input v-model="vin" placeholder="VIN (17 chars, no I/O/Q)" maxlength="17" required />
    <button :disabled="busy">{{ busy ? 'Saving...' : 'Add vehicle' }}</button>
    <p v-if="error" style="color:#b00020">{{ error }}</p>
  </form>
  <p><RouterLink to="/vehicles">Back to my vehicles</RouterLink></p>
</template>

