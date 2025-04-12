<template>
  <div class="container-fluid">
    <div class="row">

      <div class="list-group list-group-horizontal-sm">
        <div class="d-inline-flex">
          <div class="list-group-item p-1 ml-0">
            <input type="date" class="form-control input-sm" v-model="date">
          </div>

          <div class="list-group-item p-1 ml-0">
            <button class="btn btn-info btn-z" @click="getSchedule">
              <i class="fa fa-refresh align-content-center" aria-hidden="true"></i>
            </button>
          </div>
        </div>
        <div class="list-group-item p-1 ml-3">
          <div class="btn-group btn-group-toggle" data-toggle="buttons">
            <label class="btn btn-outline-info btn-z" @click="minskOrRegion = 1" for="minskOrRegion1">
              Минск
              <input type="radio" v-model="minskOrRegion" :value="1" :name="'minskOrRegion'" id="minskOrRegion1">
            </label>
            <label class="btn btn-outline-info btn-z" @click="minskOrRegion = 0" for="minskOrRegion2">
              Регионы
              <input type="radio" v-model="minskOrRegion" :value="0" id="minskOrRegion2" :name="'minskOrRegion'">
            </label>
          </div>
        </div>

      </div>

    </div>

    <div class="row">
      <div class="mt-2">
        <table class="table table-condensed table-sm table-responsive">
          <thead>
          <tr>
            <th>№</th>
            <th>Мастерская</th>
            <th>Назначен</th>
            <th>Пришел</th>
            <th>Время<br>входа</th>
            <th>Время<br>выхода</th>
          </tr>
          </thead>
          <tbody>
          <tr v-for="(x, idx) in activeShops" :key="idx" :class="getClass(x)">
            <td :class="'num-'+idx">{{ x.sort }}</td>
            <td v-text="x.name"></td>
            <td :class="(x.login_data !== null && user.id === x.login_data.id ) ? 'own': ''">
              <span v-if="x.assigned === null">нет</span>
              <span v-if="x.assigned && x.assigned.username !== undefined"
                    :title="x.assigned.phone">{{ x.assigned.username }}</span>
            </td>
            <td :class="(x.login_data !== null && user.id === x.login_data.id)? 'own': ''">
              <span v-if="x.login_data === null">нет</span>
              <span v-if="x.login_data !== null">{{ x.login_data.username }}</span>
            </td>
            <td>
              <span v-if="x.login_data !== null && x.login_data.login_time !== undefined">
                {{ x.login_data.login_time }}
              </span>
              <span v-else>нет</span>
            </td>
            <td>
              <span v-if="x.login_data !== null && x.login_data.logout_time !== undefined">
                {{ x.login_data.logout_time }}
              </span>
              <span v-else>нет</span>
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
let cities = JSON.parse(document.getElementById('cities').innerText)
cities.forEach(function (c) {
  if (c.id !== 1) {
    c.active = false;
  }
})

export default {
  name: 'LoginControl',
  data() {
    return {
      date: moment().format('YYYY-MM-DD'),
      schedule: [], // Все данные с сервера
      filteredSchedule: [], // Отфильтрованные данные
      cities: cities,
      showRows: true,
      is_capital: true,
      message: null,
      user: JSON.parse(document.getElementById('userData').innerText),
      minskOrRegion: 1 // 1 - Минск, 0 - Регионы
    }
  },
  mounted() {
    this.getSchedule();
  },
  watch: {
    minskOrRegion(newVal) {
      this.filterSchedule(newVal);
    }
  },
  methods: {
    getSchedule() {
      NProgress.start();
      let self = this;
      self.showRows = false;
      axios.get(self.apiURL()).then(function (resp) {
        self.schedule = resp.data; // Сохраняем все данные
        self.filterSchedule(self.minskOrRegion); // Фильтруем данные при первой загрузке
        NProgress.done();
        self.showRows = true;
      }).catch(function (err) {
        console.log(err);
      });
    },
    apiURL() {
      let date = moment(this.date).format('YYYY-MM-DD');
      return `/api/login-control/?date=${date}`;
    },

    filterSchedule(minskOrRegion) {
      if (minskOrRegion === 1) {
        // Фильтруем данные для Минска (is_capital = true)
        this.filteredSchedule = this.schedule.filter(el => el.is_capital === true);
      } else {
        // Фильтруем данные для регионов (is_capital = false)
        this.filteredSchedule = this.schedule.filter(el => el.is_capital === false);
      }
    },
    getClass(row) {
      if (row.login_data === null) {
        return 'unopened';
      }
      if (row.time_on < row.login_data.login_time) {
        return 'late';
      }
      return 'ok';
    }
  },
  computed: {
    activeShops() {
      return this.filteredSchedule;
    }
  }
}
</script>

<style scoped>
.list-group-item {
  border: 0;
}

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
  line-height: 100%;
}

.unopened td {
  /*background-color: #b94a48;*/
}

.late td {
  background: #ffdf7e;
}

.ok td {
  background: darkseagreen;
}

td.me {
  background-color: yellow;
}

.table td, .table th {
  padding-right: 10px;
}
</style>