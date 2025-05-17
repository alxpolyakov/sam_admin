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
            <span class="badge badge-pill" style="color: darkgrey">
              График работы по {{ user.is_capital ? 'Минску' : 'Регионам' }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <div class="mt-2">
      <div class="table-responsive">
        <table class="table table-sm fixed-layout"
               v-if="Object.keys(schedule).length">
          <thead>
          <tr>
            <th class="align-middle bg-secondary text-white">№</th>
            <th class="align-middle bg-secondary text-white">Сотрудник/Мастерская</th>
            <th v-for="(x, idx) in schedule.dates"
                :key="idx"
                :class="['align-middle', (x.dow === 0 || x.dow === 6)?'bg-danger text-white':'bg-secondary text-white']">
              <div v-text="x.text"></div>
            </th>
          </tr>
          </thead>
          <tbody v-if="showRows">
          <tr v-for="(x, num) in schedule.users"
              :key="x.id"
              :class="{'bg-purple': num % 2 === 0, 'bg-white': num % 2 !== 0, 'bg-warning': user.id === x.id}">
            <td class="align-middle"
                :class="{'bg-purple': num % 2 === 0, 'bg-white': num % 2 !== 0, 'bg-warning': user.id === x.id}">
              {{ num + 1 }}
            </td>
            <td class="align-middle"
                :class="{'bg-purple': num % 2 === 0, 'bg-white': num % 2 !== 0, 'bg-warning': user.id === x.id}">
              <span class="username-cell">{{ x.username }}</span>
            </td>
            <td v-for="(r, _i) in x.assign"
                :key="_i"
                class="align-middle">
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
.list-group-item {
  border: 0;
}

table.fixed-layout {
  table-layout: fixed;
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
}

/* Фиксированные ширины столбцов */
th:nth-child(1),
td:nth-child(1) {
  width: 12px !important;
  min-width: 12px !important;
  max-width: 12px !important;
}

th:nth-child(2),
td:nth-child(2) {
  width: 60px !important;
  min-width: 60px !important;
  max-width: 60px !important;
}

/* Остальные колонки (даты) */
th:nth-child(n+3),
td:nth-child(n+3) {
  width: 100px !important;
  min-width: 100px !important;
  max-width: 100px !important;
  word-wrap: break-word;
  white-space: normal;
}

/* Стили для строк и заголовков */
.bg-purple {
  background-color: #e6e6fa;
}

.bg-secondary {
  background-color: #798085 !important;
}

.bg-danger {
  background-color: #ec6471 !important;
}

.bg-warning {
  background-color: #ffc107 !important;
}

.table-responsive {
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
  max-height: calc(100vh - 150px);
  position: relative;
}

/* Фиксированный заголовок */
thead th {
  position: sticky;
  top: 0;
  z-index: 10;
}

/* Вертикальное выравнивание для всех ячеек */
th, td {
  vertical-align: middle !important;
}

/* Адаптивность для мобильных */
@media (min-width: 500px) and (max-width: 1250px) {
  .table-responsive {
    font-size: 0.5rem !important;
    width: 100%;
    overflow-x: visible;
    max-height: none;
    line-height: 1.1;
  }

  table.fixed-layout {
    width: 100%;
  }

  th, td {
    padding: 0.08rem !important; /* Еще меньше отступы */
  }

  /* Первая колонка (номера) */
  th:nth-child(1),
  td:nth-child(1) {
    width: 4% !important;
    min-width: 15px !important;
    font-size: 0.5rem !important;
  }

  /* Вторая колонка (имена сотрудников) */
  th:nth-child(2),
  td:nth-child(2) {
    width: 12% !important;
    min-width: 50px !important;
    overflow: hidden; /* Скрываем выходящий текст */
    font-size: 0.5rem !important;
  }

  /* Специальные стили для имен сотрудников */
  td:nth-child(2) {
    max-width: 0; /* Необходимо для работы ellipsis */
    font-size: 0.5rem !important;
  }

  /* Ячейки дней недели */
  th:nth-child(n+3),
  td:nth-child(n+3) {
    width: calc(84% / 7) !important;
    min-width: 25px !important;
    word-break: break-word;
    white-space: normal;
    text-align: center;
    padding: 0.05rem !important;
    font-size: 0.5rem !important;
  }

  /* Общие стили текста */
  td span {
    display: inline-block;
    max-width: 100%;
    overflow: hidden;
    text-overflow: ellipsis;
    font-size: 0.5rem !important;
    line-height: 1.1;
  }

  /* Дополнительные гарантии для длинных имен */
  .username-cell {
    display: inline-block;
    max-width: 100%;
    overflow: hidden;
    text-overflow: ellipsis;
  }
}

</style>