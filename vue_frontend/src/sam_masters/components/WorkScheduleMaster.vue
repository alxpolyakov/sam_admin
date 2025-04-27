<template>
  <div class="container-fluid">
    <div class="">
      <div class="list-group list-group-horizontal-sm">
        <div class="d-inline-flex">
          <div class="list-group-item p-1 ml-3">
            <input type="date"
                   title="Начальная дата"
                   name="date_from"
                   class="form-control input-sm"
                   v-model.lazy="dateFrom"
                   :max="dateTo">
          </div>

          <div class="list-group-item p-1 ml-0">
            <input type="date"
                   title="Конечная дата"
                   class="form-control input-sm"
                   name="date_to"
                   v-model.lazy="dateTo"
                   :min="dateFrom">
          </div>

          <div class="list-group-item p-1 ml-0">
            <button class="btn btn-info btn-z"
                    title="Обновить данные"
                    @click="getSchedule(true)">
              <i class="fa fa-refresh align-content-center" aria-hidden="true"></i>
            </button>
          </div>

          <!-- Кнопки для переключения дней -->
          <div class="d-inline-flex">
            <div class="list-group-item p-1 ml-0">
              <button class="btn btn-info btn-z"
                      title="Назад"
                      @click="changeDays(-1)">
                <i class="fa fa-arrow-left" aria-hidden="true"></i>
              </button>
            </div>
            <div class="list-group-item p-1 ml-0">
              <button class="btn btn-info btn-z"
                      title="Вперед"
                      @click="changeDays(1)">
                <i class="fa fa-arrow-right" aria-hidden="true"></i>
              </button>
            </div>
          </div>

          <!-- Индикатор текущего режима фильтрации -->
          <div class="list-group-item p-1 ml-3">
            <span class="badge badge-pill">
              {{ user.is_capital ? 'Минск' : 'Регионы' }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <div class="mt-2">
      <div class="table-responsive tbl-scroll ">
        <table class="table table-striped table-sm"
               v-if="Object.keys(schedule).length">
          <thead>
          <tr>
            <th class="align-content-center">№</th>
            <th class="align-content-center">Сотрудник/Мастерская</th>
            <th v-for="(x, idx) in schedule.dates"
                :key="idx">
              <div v-text="x.text" :class="(x.dow === 0 || x.dow === 6)?'rest':''"></div>
            </th>
          </tr>
          </thead>
          <tbody v-if="showRows">
          <tr v-for="(x, num) in schedule.users" :key="x.id" :class="(user.id === x.id)?'currentUser':''">
            <td v-text="num+1" class="sticky-first-col" style="width: 20px"></td>
            <td class="sticky-second-col">
              {{ x.username }}
            </td>
            <td v-for="(r, _i) in x.assign" :key="_i" style="max-width: 100px">
              <div class="form-group mb-0">
  <span>
    <span v-if="r.shop_id===null"></span>
    <span v-else-if="r.shop_id===-3">Больничный</span>
    <span v-else-if="r.shop_id===-1">Выходной</span>
    <span v-else-if="r.shop_id===-2">Отпуск</span>
    <span v-else v-text="schedule.shop_x[r.shop_id].name"
          :title="schedule.shop_x[r.shop_id].name"></span>
  </span>
              </div>
            </td>
          </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script>
import NProgress from 'nprogress';
import 'nprogress/nprogress.css';

const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
const moment = require('moment');

let prevMonday = new Date();
prevMonday.setDate(prevMonday.getDate() - (prevMonday.getDay() + 6) % 7);

export default {
  name: 'WorkScheduleMaster',
  components: {},
  data() {
    return {
      dateFrom: moment(prevMonday).format('YYYY-MM-DD'),
      dateTo: moment(prevMonday).add(6, 'days').format('YYYY-MM-DD'),
      schedule: {},
      showRows: true,
      user: JSON.parse(document.getElementById('userData').innerText),
    }
  },
  mounted() {
    this.getSchedule(true)
  },
  watch: {
    dateFrom() {
      this.validateDates();
    },
    dateTo() {
      this.validateDates();
    },
  },
  methods: {
    async getSchedule(reset) {
      if (!this.validateDates()) {
        return;
      }
      NProgress.start();
      let self = this;
      if (reset) {
        this.message = null;
      }
      self.showRows = false;

      const url = this.apiURL();
      await axios.get(url).then(function (resp) {
        self.schedule = resp.data;
        NProgress.done();
        self.showRows = true;
      }).catch(function (err) {
        console.log(err);
      });
    },

    validateDates() {
      const dateFromMoment = moment(this.dateFrom);
      const dateToMoment = moment(this.dateTo);

      if (dateToMoment.isBefore(dateFromMoment)) {
        this.$awn.warning("Дата окончания не может быть раньше начальной");
        return false;
      }

      if (dateToMoment.diff(dateFromMoment, 'days') > 31) {
        this.$awn.warning("Диапазон дат не может превышать один месяц");
        return false;
      }

      return true;
    },

    changeDays(direction) {
      const daysDiff = moment(this.dateTo).diff(moment(this.dateFrom), 'days') + 1;
      this.dateFrom = moment(this.dateFrom).add(daysDiff * direction, 'days').format('YYYY-MM-DD');
      this.dateTo = moment(this.dateTo).add(daysDiff * direction, 'days').format('YYYY-MM-DD');
      this.getSchedule(true);
    },

    apiURL() {
      let dateTo = moment(this.dateTo).format('YYYY-MM-DD');
      let dateFrom = moment(this.dateFrom).format('YYYY-MM-DD');
      let url = `/api/work-schedule/?dateFrom=${dateFrom}&dateTo=${dateTo}`;

      // Добавляем фильтр по is_capital
      if (this.user.is_capital) {
        url += `&is_capital=true`;
      } else {
        url += `&is_capital=false`;
      }

      return url;
    }
  }
}
</script>

<style scoped>
table {
  min-width: 1000px;
}

th:nth-child(1),
td:nth-child(1) {
  width: 20px !important; /* № */
  min-width: 20px !important;
  max-width: 20px !important;
}

th:nth-child(2),
td:nth-child(2) {
  width: 250px !important; /* Сотрудник/Мастерская */
  min-width: 250px !important;
  max-width: 250px !important;
}

/* Остальные колонки (даты) будут равномерно распределены */
th:nth-child(n+3),
td:nth-child(n+3) {
  width: auto;
  min-width: 200px; /* Минимальная ширина для дат */
  max-width: 200px; /* Максимальная (если нужно ограничить) */
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap; /* Запрещаем перенос текста */
}

.tbl-scroll {
  width: 100%;
  overflow-x: auto;
  overflow-y: auto;
  max-height: 75vh;
}

.rest {
  color: #e33f4f;
}

.currentUser td {
  background-color: yellow;
}

.list-group-item {
  border: 0;
}

.sticky-first-col {
  position: sticky;
  left: 1px;
  background-color: white;
  z-index: 1;
}

.sticky-second-col {
  position: sticky;
  left: 22px;
  background-color: white;
  z-index: 1;
  width: 14%;
  max-width: 250px;
}

.table thead th {
  position: sticky;
  top: 1px;
  background-color: white;
  z-index: 2;
}

.badge {
  font-size: 0.9rem;
  padding: 0.5em 0.75em;
}

.btn-z {
  width: 34px;
  height: 34px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
}
</style>