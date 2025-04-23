<template>
  <div class="container-fluid columns-container">
    <div class="text-left">
      <h5>Не участвуют в расписании</h5>
      <div class="scrollable-column">
        <draggable v-model.lazy="inactive" group="people" @start="drag=true" @end="drag=false" @change="logInactive">
          <button class="btn btn-outline-secondary btn-sm btn-block text-left"
                  v-for="(u, idx) in inactive" :key="idx">
            {{ u.username }}
          </button>
        </draggable>
      </div>
    </div>

    <div class="text-left">
      <h5>Участвуют в расписании</h5>
      <div class="scrollable-column">
        <draggable v-model.lazy="active" group="people" @start="drag=true" @end="drag=false" @change="logActive">
          <button class="btn btn-outline-secondary btn-sm btn-block text-left"
                  v-for="(u, idx) in active" :key="idx">
            {{ u.sort_schedule }}. {{ u.username }}
          </button>
        </draggable>
      </div>
    </div>

    <div class="col text-left">
      <button class="btn btn-info btn-z" @click="save()">
        <i class="fa-solid fa-floppy-disk"></i>&nbsp;Сохранить
      </button>
    </div>
  </div>
</template>

<script>
import NProgress from 'nprogress';
import 'nprogress/nprogress.css';
import axios from 'axios';
import draggable from 'vuedraggable';

axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';

export default {
  name: 'ScheduleConfig',
  components: {draggable},
  data() {
    return {
      users: [],
      drag: false,
      active: [],
      inactive: [],
      hasUnsavedChanges: false
    }
  },
  computed: {
    sortedActiveUsers() {
      return this.active.slice().sort((a, b) => a.sort_schedule - b.sort_schedule);
    }
  },
  mounted() {
    this.init();
    window.addEventListener('beforeunload', this.handleBeforeUnload);
  },
  beforeDestroy() {
    window.removeEventListener('beforeunload', this.handleBeforeUnload);
  },
  methods: {
    init() {
      NProgress.start();
      axios.get('/api/workers/?task=schedule-config&is_capital=true').then(resp => {
        this.active = [];
        this.inactive = [];
        this.users = resp.data;
        this.users.forEach(u => {
          if (u.is_capital === true) {   //Выводим пока только Минск
            if (u.sort_schedule === null) {
              this.inactive.push(u);
            } else {
              this.active.push(u);
            }
          }

        });
        this.hasUnsavedChanges = false;
        NProgress.done();
      }).catch(err => {
        console.error(err);
      });
    },
    save() {
      const data = [...this.active, ...this.inactive];
      axios.post('/api/workers/sort/', data).then(resp => {
        console.log(resp.data);
        this.init();
        this.$awn.success('Все изменения успешно сохранены');
        this.hasUnsavedChanges = false;
      }).catch(err => {
        console.error(err);
        this.$awn.alert(err);
      });
    },
    logActive(el) {
      console.log('logActive', el);
      if (el.moved !== undefined || el.added !== undefined) {
        this.updateSortSchedule();
      }
      if (el.removed !== undefined) {
        this.active.splice(el.removed.oldIndex, 0);
      }
      this.hasUnsavedChanges = true;
    },
    logInactive(el) {
      console.log('logInactive', el);
      if (el.removed !== undefined) {
        this.inactive.splice(el.removed.oldIndex, 0);
      }
      if (el.added !== undefined) {
        this.inactive.forEach(u => {
          u.sort_schedule = null;
        });
      }
      this.hasUnsavedChanges = true;
    },
    updateSortSchedule() {
      let c = 1;
      this.active.forEach(u => {
        u.sort_schedule = c;
        c++;
      });
    },
    handleBeforeUnload(event) {
      if (this.hasUnsavedChanges) {
        event.preventDefault();
        event.returnValue = 'Вы не нажали кнопку "Сохранить". Изменения будут утеряны.';
      }
    }
  }
}
</script>

<style scoped>
.columns-container {
  display: inline-flex;
  gap: 20px;

}

.scrollable-column {
  overflow-y: auto;
  border: 0;
  padding: 0;
  height: calc(80vh - 50px);
  will-change: transform;
  width: 290px;
}

.scrollable-column .btn {
  border-radius: 0;
  margin: 0;
  min-width: 2rem;
}

.btn:first-child {
  border-top: 1px solid #ccc;
}

h5 {
  font-size: 1rem;
}
</style>