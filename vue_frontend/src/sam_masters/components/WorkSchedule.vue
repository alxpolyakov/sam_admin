<template>
  <div class="container-fluid">
    <div class="row">
      <div class="col-2 form-group">
        <input type="week" class="form-control" v-model="dateFrom" >
      </div>
      <div class="col-2">
        <button class=" btn btn-secondary" @click="getSchedule(true)">
          <i class="fa fa-refresh" aria-hidden="true"></i>&nbsp;Обновить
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
      <div class="col-5 text-right" v-if="user.gids.indexOf(1)!==-1">
        <button  class=" btn btn-primary" @click="save()"><i class="fa-solid fa-floppy-disk"></i>&nbsp;Сохранить</button>
      </div>
    </div>
    <div class="row" style="display: none" v-if="showCities">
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

    <div class="row" v-if="message">
      <div class="col-12">
        <div class="alert alert-success alert-dismissible fade show" role="alert">
          {{ message }}
          <button type="button" class="close" data-dismiss="alert" aria-label="Закрыть">
            <span aria-hidden="true">&times;</span>
          </button>
        </div>
      </div>
    </div>
    <div class="row">
      <div class="col-12 tbl-scroll">
        <table class="table table-striped table-condensed table-sm" v-if="Object.keys(schedule).length">
          <thead>
          <tr>
            <th colspan="2"></th>
            <th v-for="(x, idx) in schedule.dates"
                :key="idx" v-text="x.text"
                :class="(x.dow === 0 || x.dow === 6)?'rest':''"
            ></th>
          </tr>
          </thead>
          <tbody v-if="showRows">
          <tr v-for="(x, num) in schedule.users" :key="x.id" :class="(user.id === x.id)?'currentUser':''">
            <td  v-text="num+1"></td>
            <td  v-text="x.username"></td>
            <td   v-for="(r, _i) in x.assign" :key="_i">
              <div class="form-group mb-0">
                <select v-model="r.shop_id" class="form-control form-control-sm"
                        v-if="user.gids.indexOf(1) !== -1">
                  <option :value="null">Не назначено</option>
                  <option v-for="(s, _j) in shop_options(x.shops)" :key="_j"
                          :value="s.id" v-text="s.name"></option>
                  <option :value="-3">Больничный</option>
                  <option :value="-1">Выходной</option>
                  <option :value="-2">Отпуск</option>
                </select>
                <span v-else>
                  <span v-if="r.shop_id===null">Не назначено</span>
                  <span v-else-if="r.shop_id===-3">Больничный</span>
                  <span v-else-if="r.shop_id===-1">Выходной</span>
                  <span v-else-if="r.shop_id===-2">Отпуск</span>
                  <span v-else v-text="schedule.shop_x[r.shop_id].name"></span>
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

// const products = JSON.parse(document.getElementById('AllProducts').innerText)
// const productX = {}
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
const moment = require('moment');
// import * as _ from 'lodash'
let cities = JSON.parse(document.getElementById('cities').innerText)
cities.forEach(function (c) {
  if(c.id!==1){
    c.active = false;
  }
})
let prevMonday = new Date();
prevMonday.setDate(prevMonday.getDate() - (prevMonday.getDay() + 6) % 7);

export default {
  name: 'WorkSchedule',
  data() {
    return {
      dateFrom: moment(prevMonday).format('YYYY')+'-W' +  moment(prevMonday).format('ww'),
      dateTo: moment(prevMonday).add(6, 'days').format('YYYY-MM-DD'),
      schedule: {},
      cities: cities,
      minskOrRegion: 1,
      showRows: true,
      message: null,
      user: JSON.parse(document.getElementById('userData').innerText),
      showCities: true,
      activeCities: [1]
    }
  },
  mounted() {
    this.getSchedule(true)

  },
  methods: {
    getSchedule(reset) {
      let self = this;
      if (reset) {
        this.message = null;
      }
      self.showRows = false
      axios.get(self.apiURL()).then(function (resp) {
        self.schedule = resp.data
        self.showRows = true
      }).catch(function (err) {
        console.log(err);
      });
    },
    shop_options(ids) {
      let options = []
      for (let c = 0; c < ids.length; c++) {
        if (this.schedule.shop_x[ids[c]] !== undefined) {
          options.push(this.schedule.shop_x[ids[c]])
        }
      }
      return options
    },
    save() {
      let postData = []
      let self = this
      self.schedule.users.forEach(function (user) {
        user.assign.forEach(function (assign) {
          postData.push(assign)
        })
      })
      axios.post(self.apiURL(), postData).then(function (resp) {
        console.log(resp)
        self.message = resp.data.message
        self.schedule = resp.data
        // self.getSchedule(false);
      }).catch(function (err) {
        console.log(err)
      })
    },
    apiURL() {
      let cities = []
      this.cities.forEach(function (c) {
        if (c.active) {
          cities.push(c.id)
        }
      })
      cities = cities.join(',')
      let dateTo = moment(this.dateFrom).add(6, 'days').format('YYYY-MM-DD')
      let dateFrom = moment(this.dateFrom).format('YYYY-MM-DD')
      return `/api/work-schedule/?dateFrom=${dateFrom}&dateTo=${dateTo}&cities=${cities}`
    },
    changeCities(val) {

      let self = this;
      self.minskOrRegion = val;
      console.log(self.minskOrRegion)
      self.activeCities = []
      for (let c=0;c<self.cities.length;c++){
        if(self.minskOrRegion > 0) {
          if(self.cities[c].id === 1) {
            self.activeCities.push(self.cities[c].id)
            self.cities[c].active = true
          } else {
            self.cities[c].active = false
          }
        } else {
          if(self.cities[c].id === 1) {
            self.cities[c].active = false
          } else {
            self.cities[c].active = true
            self.activeCities.push(self.cities[c].id)
          }


        }
      }

    },

  },

  computed: {
    assignedShops() {
      let res = {}
      let self = this
      self.schedule.dates.forEach(function (d) {
        res[d.string] = {
          sid: []
        }
      })
      return res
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
</style>
