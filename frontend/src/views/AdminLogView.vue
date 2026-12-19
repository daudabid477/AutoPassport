<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api'

const vehicles = ref([])
const selectedVehicle = ref(null)
const vinQuery = ref('')
const loading = ref(true)
const searchError = ref('')

// Log form state
const serviceType = ref('oil_change')
const mileageKm = ref(0)
const cost = ref(0)
const serviceDate = ref(new Date().toISOString().slice(0, 10))
const description = ref('')
const busy = ref(false)
const formError = ref('')
const formSuccess = ref('')
const recentLogs = ref([])

async function loadAllVehicles() {
  loading.value = true
  searchError.value = ''
  vinQuery.value = ''
  try {
    vehicles.value = await api('/admin/vehicles')
  } catch (e) {
    searchError.value = e.message
  } finally {
    loading.value = false
  }
}

async function searchByVin() {
  const vin = vinQuery.value.trim()
  if (!vin) return loadAllVehicles()
  loading.value = true
  searchError.value = ''
  try {
    const found = await api(`/admin/vehicles?vin=${encodeURIComponent(vin)}`)
    vehicles.value = [found]
    selectVehicle(found)
  } catch (e) {
    vehicles.value = []
    selectedVehicle.value = null
    searchError.value = e.message
  } finally {
    loading.value = false
  }
}

function selectVehicle(v) {
  selectedVehicle.value = v
  formError.value = ''
  formSuccess.value = ''
}

async function submitLog() {
  if (!selectedVehicle.value) return
  formError.value = ''
  formSuccess.value = ''
  busy.value = true
  try {
    const created = await api(`/admin/vehicles/${selectedVehicle.value.id}/logs`, {
      method: 'POST',
      body: {
        service_type: serviceType.value,
        mileage_km: mileageKm.value,
        cost: cost.value,
        service_date: serviceDate.value,
        description: description.value || null,
      },
    })
    recentLogs.value.unshift({ ...created, plate: selectedVehicle.value.plate_number })
    formSuccess.value = `Added ${created.service_type} log (#${created.id}) for ${selectedVehicle.value.plate_number}.`
    description.value = ''
  } catch (e) {
    formError.value = e.message
  } finally {
    busy.value = false
  }
}

async function deleteLog(logId) {
  formError.value = ''
  try {
    await api(`/admin/logs/${logId}`, { method: 'DELETE' })
    recentLogs.value = recentLogs.value.filter((l) => l.id !== logId)
  } catch (e) {
    formError.value = e.message
  }
}

onMounted(loadAllVehicles)
</script>

<template>
  <h2>Workshop Admin — Service Logs</h2>

  <!-- Step 1: Find or pick a vehicle -->
  <form @submit.prevent="searchByVin" style="display:flex;gap:.5rem;margin-bottom:1rem;max-width:500px">
    <input v-model="vinQuery" placeholder="Search by exact 17-char VIN..." style="flex:1" />
    <button type="submit">Search VIN</button>
    <button type="button" @click="loadAllVehicles">Show All</button>
  </form>

  <p v-if="searchError" style="color:#b00020">{{ searchError }}</p>
  <p v-if="loading">Loading vehicles...</p>
  <p v-else-if="vehicles.length === 0">No matching vehicles found.</p>

  <table v-else border="1" cellpadding="8" cellspacing="0" style="border-collapse:collapse;width:100%;max-width:900px;margin-bottom:1.5rem">
    <thead>
      <tr>
        <th>ID</th>
        <th>Car</th>
        <th>Plate</th>
        <th>VIN</th>
        <th>Action</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="v in vehicles" :key="v.id" :style="selectedVehicle?.id === v.id ? 'background:#eef6ff' : ''">
        <td>{{ v.id }}</td>
        <td>{{ v.year }} {{ v.make }} {{ v.model }}</td>
        <td>{{ v.plate_number }}</td>
        <td><code>{{ v.vin }}</code></td>
        <td><button @click="selectVehicle(v)">{{ selectedVehicle?.id === v.id ? 'Selected' : 'Select' }}</button></td>
      </tr>
    </tbody>
  </table>

  <!-- Step 2: Post a verified log for the selected vehicle -->
  <section v-if="selectedVehicle" style="border:1px solid #ccc;padding:1rem;max-width:420px;margin-bottom:1.5rem">
    <h3>Add Log for {{ selectedVehicle.year }} {{ selectedVehicle.make }} {{ selectedVehicle.model }} ({{ selectedVehicle.plate_number }})</h3>
    <form @submit.prevent="submitLog" style="display:grid;gap:.75rem">
      <label>
        Service type
        <select v-model="serviceType" style="display:block;width:100%;margin-top:.25rem">
          <option value="oil_change">oil_change</option>
          <option value="repair">repair</option>
          <option value="inspection">inspection</option>
          <option value="tyre">tyre</option>
          <option value="brake">brake</option>
          <option value="battery">battery</option>
        </select>
      </label>
      <label>
        Mileage (km)
        <input v-model.number="mileageKm" type="number" min="0" required style="display:block;width:100%;margin-top:.25rem" />
      </label>
      <label>
        Cost
        <input v-model.number="cost" type="number" step="0.01" min="0" required style="display:block;width:100%;margin-top:.25rem" />
      </label>
      <label>
        Service date
        <input v-model="serviceDate" type="date" required style="display:block;width:100%;margin-top:.25rem" />
      </label>
      <label>
        Description (optional)
        <input v-model="description" placeholder="e.g. 5W-30 synthetic oil + filter" style="display:block;width:100%;margin-top:.25rem" />
      </label>
      <button :disabled="busy">{{ busy ? 'Saving...' : 'Post Verified Log' }}</button>
      <p v-if="formError" style="color:#b00020">{{ formError }}</p>
      <p v-if="formSuccess" style="color:#0a7d32">{{ formSuccess }}</p>
    </form>
  </section>

  <!-- Step 3: Logs added during this session -->
  <section v-if="recentLogs.length > 0">
    <h3>Logs Added This Session</h3>
    <table border="1" cellpadding="8" cellspacing="0" style="border-collapse:collapse;width:100%;max-width:900px">
      <thead>
        <tr>
          <th>ID</th>
          <th>Plate</th>
          <th>Date</th>
          <th>Type</th>
          <th>Mileage</th>
          <th>Cost</th>
          <th>Action</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="log in recentLogs" :key="log.id">
          <td>{{ log.id }}</td>
          <td>{{ log.plate }}</td>
          <td>{{ log.service_date }}</td>
          <td>{{ log.service_type }}</td>
          <td>{{ log.mileage_km.toLocaleString() }} km</td>
          <td>{{ log.cost.toFixed(2) }}</td>
          <td><button @click="deleteLog(log.id)">Delete</button></td>
        </tr>
      </tbody>
    </table>
  </section>
</template>