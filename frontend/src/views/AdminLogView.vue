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

  <form @submit.prevent="searchByVin" class="search-bar">
    <input v-model="vinQuery" placeholder="Search by exact 17-char VIN..." />
    <button type="submit">Search VIN</button>
    <button type="button" class="btn-secondary" @click="loadAllVehicles">Show All</button>
  </form>

  <p v-if="searchError" class="alert alert-error">{{ searchError }}</p>
  <p v-if="loading" class="muted">Loading vehicles...</p>

  <section v-else-if="vehicles.length === 0" class="card">
    <p class="muted" style="margin:0">No matching vehicles found.</p>
  </section>

  <div v-else class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>Vehicle</th>
          <th>Plate</th>
          <th>VIN</th>
          <th>Action</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="v in vehicles" :key="v.id" :class="{ 'row-selected': selectedVehicle?.id === v.id }">
          <td>{{ v.id }}</td>
          <td>{{ v.year }} {{ v.make }} {{ v.model }}</td>
          <td><strong>{{ v.plate_number }}</strong></td>
          <td><code class="vin">{{ v.vin }}</code></td>
          <td>
            <button
              :class="selectedVehicle?.id === v.id ? 'btn-sm' : 'btn-secondary btn-sm'"
              @click="selectVehicle(v)"
            >
              {{ selectedVehicle?.id === v.id ? 'Selected' : 'Select' }}
            </button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>

  <section v-if="selectedVehicle" class="card" style="max-width:480px">
    <h3>
      Add Log for {{ selectedVehicle.year }} {{ selectedVehicle.make }} {{ selectedVehicle.model }}
      ({{ selectedVehicle.plate_number }})
    </h3>
    <form @submit.prevent="submitLog" class="form-grid">
      <label class="field">
        Service Type
        <select v-model="serviceType">
          <option value="oil_change">oil_change</option>
          <option value="repair">repair</option>
          <option value="inspection">inspection</option>
          <option value="tyre">tyre</option>
          <option value="brake">brake</option>
          <option value="battery">battery</option>
        </select>
      </label>
      <label class="field">
        Mileage (km)
        <input v-model.number="mileageKm" type="number" min="0" required />
      </label>
      <label class="field">
        Cost
        <input v-model.number="cost" type="number" step="0.01" min="0" required />
      </label>
      <label class="field">
        Service Date
        <input v-model="serviceDate" type="date" required />
      </label>
      <label class="field">
        Description (optional)
        <input v-model="description" placeholder="e.g. 5W-30 synthetic oil + filter" />
      </label>
      <button :disabled="busy">{{ busy ? 'Saving...' : 'Post Verified Log' }}</button>
      <p v-if="formError" class="alert alert-error">{{ formError }}</p>
      <p v-if="formSuccess" class="alert alert-success">{{ formSuccess }}</p>
    </form>
  </section>

  <section v-if="recentLogs.length > 0">
    <h3>Logs Added This Session</h3>
    <div class="table-wrap">
      <table>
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
            <td><strong>{{ log.plate }}</strong></td>
            <td>{{ log.service_date }}</td>
            <td><span class="badge">{{ log.service_type }}</span></td>
            <td>{{ log.mileage_km.toLocaleString() }} km</td>
            <td>{{ log.cost.toFixed(2) }}</td>
            <td><button class="btn-danger btn-sm" @click="deleteLog(log.id)">Delete</button></td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
