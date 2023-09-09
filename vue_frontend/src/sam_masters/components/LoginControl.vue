<template>
  <div class="container-fluid">
    <div class="row">
      <div class="col-2 form-group">
        <input type="date" class="form-control" v-model="date" >
      </div>
      <div class="col-2">
        <button class="btn-sm btn btn-secondary" @click="getSchedule(true)">
          Обновить
        </button>
      </div>
    </div>
    <div class="row">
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
        <table class="table table-striped table-condensed table-sm">
          <thead>
            <tr>
              <th>№</th>
              <th>Мастерская</th>
              <th>Назначен</th>
              <th>Пришел</th>
              <th>Время открытия</th>
              <th>Время входа</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(x, idx) in activeShops" :key="x.id">
              <td>{{idx+1}}</td>
              <td v-text="x.name"></td>
              <td>
                <span v-if="x.assigned === null">нет</span>
                <span v-if="x.assigned && x.assigned.username !== undefined" >{{x.assigned.username}}</span>
              </td>
              <td>
                <span v-if="x.login_data === null">нет</span>
                <span v-if="x.login_data !== null">{{x.login_data.username}}</span>
              </td>
              <td v-text="x.time_on"></td>
              <td>
                <span v-if="x.login_data !== null && x.login_data.time !== undefined">
                  {{x.login_data.time}}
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
  if(c.id!==1){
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
      user: JSON.parse(document.getElementById('userData').innerText)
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
  },
  computed: {
    activeShops() {
      let ret = []
      let selectedCities = []
      this.cities.forEach(function (c) {
        if(c.active) {
          selectedCities.push(c.id)
        }
      })
      this.schedule.forEach(function (el) {
        if (selectedCities.indexOf(el.city_id) !== -1){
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
</style>
