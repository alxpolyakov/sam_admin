<template>
  <div class="container-fluid">
    <div class="row">
      <div class="col-4">
        <h5>Участвуют в расписании</h5>
      </div>
      <div class="col-8 text-right">
        <button class="btn btn-primary" @click="save()"><i class="fa-solid fa-floppy-disk"></i>&nbsp;Сохранить</button>
      </div>
    </div>
    <div class="row">
      <div class="col-4 px-3">
        <draggable v-model="active" group="people" @start="drag=true" @end="drag=false" @change="logActive">
          <button class="btn btn-outline-secondary btn-sm btn-block text-left"
                  v-for="(u, idx) in active" :key="idx"
                  v-text="`${u.sort_schedule}. ${u.username}`">
          </button>
        </draggable>
      </div>
      <div class="col-4 px-3">
        <draggable v-model="inactive" group="people" @start="drag=true" @end="drag=false" @change="logInactive">
          <button class="btn btn-outline-secondary btn-sm btn-block text-left"
                  v-for="(u, idx) in inactive" :key="idx"
                  v-text="`${u.username}`">
          </button>
        </draggable>
      </div>
    </div>
  </div>
</template>

<script>
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
import draggable from 'vuedraggable'

export default {
  name: 'ScheduleConfig',
  components: {draggable},
  data() {
    return {
      users: [],
      drag: false,
      active: [],
      inactive: [],
      hasUnsavedChanges: false // Флаг для отслеживания несохраненных изменений
    }
  },
  mounted() {
    this.init()
    // Добавляем обработчик события beforeunload
    window.addEventListener('beforeunload', this.handleBeforeUnload)
  },
  beforeDestroy() {
    // Удаляем обработчик события beforeunload при уничтожении компонента
    window.removeEventListener('beforeunload', this.handleBeforeUnload)
  },
  methods: {
    init() {
      let self = this
      axios.get('/api/workers/?task=schedule-config').then(function (resp) {
        // Очищаем массивы перед заполнением
        self.active = []
        self.inactive = []

        self.users = resp.data
        self.users.forEach(function (u) {
          if (u.sort_schedule === null) {
            self.inactive.push(u)
          } else {
            self.active.push(u)
          }
        })
        // Сбрасываем флаг несохраненных изменений после инициализации
        self.hasUnsavedChanges = false
      }).catch(function (err) {
        console.log(err)
      })
    },
    save() {
      let self = this
      let data = [...self.active, ...self.inactive]
      axios.post('/api/workers/sort/', data).then(function (resp) {
        console.log(resp.data)
        self.init() // Перезагружаем данные после сохранения
        alert('Данные сохранены')
        // Сбрасываем флаг несохраненных изменений после сохранения
        self.hasUnsavedChanges = false
      }).catch(function (err) {
        console.log(err)
      })
    },
    logActive(el) {
      console.log('logActive', el)
      if (el.moved !== undefined) {
        this.updateSortSchedule()
      }
      if (el.added !== undefined) {
        this.updateSortSchedule()
      }
      if (el.removed !== undefined) {
        this.active.splice(el.removed.oldIndex, 0)
      }
      // Устанавливаем флаг несохраненных изменений
      this.hasUnsavedChanges = true
    },
    logInactive(el) {
      console.log('logInactive', el)
      if (el.removed !== undefined) {
        this.inactive.splice(el.removed.oldIndex, 0)
      }
      if (el.added !== undefined) {
        this.inactive.forEach(function (u) {
          u.sort_schedule = null
        })
      }
      // Устанавливаем флаг несохраненных изменений
      this.hasUnsavedChanges = true
    },
    updateSortSchedule() {
      let c = 1
      this.active.forEach(function (u) {
        u.sort_schedule = c
        c++
      })
    },
    handleBeforeUnload(event) {
      // Если есть несохраненные изменения, показываем предупреждение
      if (this.hasUnsavedChanges) {
        event.preventDefault()
        event.returnValue = 'Вы не нажали кнопку "Сохранить". Изменения будут утеряны.'
      }
    }
  }
}
</script>

<style scoped>
.tbl-scroll {
  max-width: 100%;
  overflow-x: scroll;
}

.rest {
  color: #721c24;
}

.currentUser {
  background-color: yellow;
}

.table-sm th, .table-sm td {
  padding: 0.15rem;
  font-size: 1rem;
}

option.busy {
  background-color: #721c24;
}

.btn-outline-secondary {
  color: #212529;
}
</style>