<template>
  <div class="container-fluid">
    <div class="row">
      <div class="col-2 form-group">
        <input type="date" class="form-control" v-model="date">
      </div>
      <div class="col-2">
        <button class="btn-sm btn btn-secondary" @click="getSchedule(true)">
          Показать
        </button>
      </div>
      <div class="col-3">
        <div class="btn-group btn-group-toggle" data-toggle="buttons">
          <label class="btn btn-warning" @click="changeCities(1)" for="minskOrRegion1">
            Минск
            <input type="radio" v-model="minskOrRegion" :value="1"
                   :name="'minskOrRegion'" id="minskOrRegion1"
                   @input="changeCities(1)"></label>
          <label class="btn btn-warning" @click="changeCities(-1)" for="minskOrRegion2">
            <input type="radio" v-model="minskOrRegion" :value="0" id="minskOrRegion2"
                   :name="'minskOrRegion'"
                   @input="changeCities(-1)"> Регионы
          </label>
        </div>
      </div>
    </div>
    <div class="row" v-if="false">
      <div class="col-12 form-group">
        <div class="form-check form-check-inline" v-for="x in cities" :key="x.id">
          <input class="form-check-input"
                 type="checkbox" :id="'city-'+x.id" :value="x.id" v-model="x.active"
                 @change="getSchedule()"
          >
          <label class="form-check-label" :for="'city-'+x.id">{{ x.name }}</label>
        </div>
      </div>
    </div>
    <div class="row">
      <div class="col-12">
        <table class="table table-condensed table-sm table-responsive">
          <thead>
          <tr>
            <th>№</th>
            <th>Мастерская</th>
            <th v-if="minskOrRegion > 0">Назначен</th>
            <th>Пришел</th>
            <th>Время<br>входа</th>
            <th>Время<br>выхода</th>
          </tr>
          </thead>
          <tbody>
          <tr v-for="(x, idx) in activeShops" :key="idx" :class="getClass(x)">
            <td :class="'num-'+idx">{{ x.sort }}</td>
            <td v-text="x.name"></td>
            <td v-if="minskOrRegion > 0" :class="(x.login_data !== null && user.id === x.login_data.id ) ? 'own': ''">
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

// const products = JSON.parse(document.getElementById('AllProducts').innerText)
// const productX = {}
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
      schedule: [],
      cities: cities,
      showRows: true,
      message: null,
      user: JSON.parse(document.getElementById('userData').innerText),
      minskOrRegion: 1
    }
  },
  mounted() {
    this.getSchedule()

  },
  methods: {
    getSchedule() {
      let self = this;
      self.showRows = false
      axios.get(self.apiURL()).then(function (resp) {
        self.schedule = resp.data
        self.showRows = true
      }).catch(function (err) {
        console.log(err);
      });
    },
    apiURL() {
      let cities = []
      this.cities.forEach(function (c) {
        if (c.active) {
          cities.push(c.id)
        }
      })
      cities = cities.join(',')
      let date = moment(this.date).format('YYYY-MM-DD')
      return `/api/login-control/?date=${date}`
    },
    changeCities(val) {

      let self = this;
      self.minskOrRegion = val;
      console.log(self.minskOrRegion)
      self.activeCities = []
      for (let c = 0; c < self.cities.length; c++) {
        if (self.minskOrRegion > 0) {
          if (self.cities[c].id === 1) {
            self.activeCities.push(self.cities[c].id)
            self.cities[c].active = true
          } else {
            self.cities[c].active = false
          }
        } else {
          if (self.cities[c].id === 1) {
            self.cities[c].active = false
          } else {
            self.cities[c].active = true
            self.activeCities.push(self.cities[c].id)
          }


        }
      }
      self.getSchedule()
    },
    getClass(row) {
      if (row.login_data === null) {
        return 'unopened'
      }
      if (row.time_on < row.login_data.login_time) {
        return 'late'
      }
      return 'ok'
    }
  },
  computed: {
    activeShops() {
      let ret = []
      let selectedCities = []
      this.cities.forEach(function (c) {
        if (c.active) {
          selectedCities.push(c.id)
        }
      })
      console.log(selectedCities)
      this.schedule.forEach(function (el) {
        console.log(el.id, el.city_id)
        if (selectedCities.indexOf(el.city_id) !== -1) {
          ret.push(el)
        }
      })
      return ret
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
