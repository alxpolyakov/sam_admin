<template>
  <div class="p-1">
    <div class="d-inline-flex">
      <div class="btn-group btn-group-toggle mb-3 ml-3" data-toggle="buttons">

        <button class="btn btn-outline-info btn-z"
                :class="{'btn-info text-white': showCapital, 'btn-outline-info': !showCapital}"
                @click="setCapitalFilter(true)">
          Минск
        </button>

        <button class="btn btn-outline-info btn-z"
                :class="{'btn-info text-white': !showCapital, 'btn-outline-info': showCapital}"
                @click="setCapitalFilter(false)">
          Регионы
        </button>
      </div>

      <button class="btn btn-info btn-z ml-5" style="height: 26px"
              @click="save()">
        <i class="fa-solid fa-floppy-disk"></i>&nbsp;Сохранить
      </button>
    </div>


    <div class="container-fluid columns-container">

      <div class="text-left">
        <h5>Участвуют в графике</h5>
        <div class="scrollable-column">
          <draggable v-model.lazy="active" group="people" @start="drag=true" @end="drag=false" @change="logActive">
            <button class="btn btn-outline-secondary btn-sm btn-block text-left"
                    v-for="(u, idx) in active" :key="idx">
              <!--              {{ u.sort_schedule }}.-->
              {{ u.username }}
            </button>
          </draggable>
        </div>
      </div>

      <div class="text-left">
        <h5>Не участвуют в графике</h5>
        <div class="scrollable-column">
          <draggable v-model.lazy="inactive" group="people" @start="drag=true" @end="drag=false" @change="logInactive">
            <button class="btn btn-outline-secondary btn-sm btn-block text-left"
                    v-for="(u, idx) in inactive" :key="idx">
              {{ u.username }}
            </button>
          </draggable>
        </div>
      </div>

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
      hasUnsavedChanges: false,
      showCapital: true // Default to Minsk
    }
  },
  computed: {
    sortedActiveUsers() {
      return this.active.slice().sort((a, b) => a.sort_schedule - b.sort_schedule);
    }
  },
  watch: {
    showCapital() {
      this.init();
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
      axios.get('/api/workers/?task=schedule-config&is_capital=' + this.showCapital).then(resp => {
        this.active = [];
        this.inactive = [];
        this.users = resp.data;
        this.users.forEach(u => {
          if (u.sort_schedule === null) {
            this.inactive.push(u);
          } else {
            this.active.push(u);
          }
        });
        this.hasUnsavedChanges = false;
        NProgress.done();
      }).catch(err => {
        console.error(err);
      });
    },
    setCapitalFilter(isCapital) {
      if (this.showCapital === isCapital) return;

      if (this.hasUnsavedChanges) {
        if (!confirm('У вас есть несохраненные изменения. Переключение сбросит их. Продолжить?')) {
          return;
        }
      }

      this.showCapital = isCapital;
      this.init();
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