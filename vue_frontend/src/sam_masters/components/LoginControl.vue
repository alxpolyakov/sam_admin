<template>
  <div class="container-fluid">
    <div class="row">
      <div class="list-group list-group-horizontal-sm">
        <div class="d-inline-flex">
          <div class="list-group-item p-1 ml-0">
            <input type="date" class="form-control input-sm" v-model="date">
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
          <tr v-for="(shop, index) in activeShops" :key="shop.id || index" :class="getRowClass(shop)">
            <td :class="'num-' + index">{{ shop.sort }}</td>
            <td>{{ shop.name }}</td>

            <!-- Назначенный сотрудник -->
            <td :class="{ 'own': isCurrentUser(shop.login_data) }">
              <template v-if="shop.assigned">
                <span :title="shop.assigned.phone">{{ shop.assigned.username }}</span>
              </template>
              <template v-else>
                нет
              </template>
            </td>

            <!-- Фактически пришедший сотрудник -->
            <td :class="{ 'own': isCurrentUser(shop.login_data) }">
              <template v-if="shop.login_data">
                {{ shop.login_data.user.username }}
              </template>
              <template v-else>
                нет
              </template>
            </td>

            <!-- Время входа -->
            <td>
              {{ shop.login_data && shop.login_data.login_time ? shop.login_data.login_time : 'нет' }}
            </td>

            <!-- Время выхода -->
            <td>
              {{ shop.login_data && shop.login_data.logout_time ? shop.login_data.logout_time : 'нет' }}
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
    },
    date() {
      this.getSchedule();
    }
  },
  methods: {
    isCurrentUser(loginData) {
      return loginData !== null && this.user.id === loginData.id;
    },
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
    getRowClass(row) {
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