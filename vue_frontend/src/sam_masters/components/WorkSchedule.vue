<template>
  <div class="container-fluid">
    <div class="row">
      <div class="col-2 form-group">
        <input type="date" class="form-control" v-model="dateFrom">
      </div>
      <div class="col-2 form-group">
        <input type="date" class="form-control" v-model="dateTo">
      </div>

      <div class="col-2">
        <button class=" btn btn-secondary" @click="getSchedule(true)">
          <i class="fa fa-refresh" aria-hidden="true"></i>&nbsp;Показать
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
      <div class="col-3 text-right" v-if="user.gids.indexOf(1)!==-1">
        <button class=" btn btn-primary" @click="save()"><i class="fa-solid fa-floppy-disk"></i>&nbsp;Сохранить</button>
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
        <table class="table table-striped table-condensed table-sm table-responsive"
               v-if="Object.keys(schedule).length">
          <thead>
          <tr>
            <th class="align-content-center text-center">№</th>
            <th class="align-content-center text-center">Сотрудник/Мастерская</th>
            <th v-for="(x, idx) in schedule.dates"
                :key="idx"
                class="text-center"

            >
              <div v-text="x.text" :class="(x.dow === 0 || x.dow === 6)?'rest':''"></div>
              <button class="btn btn-sm btn-block btn-primary"
                      v-if="assignedShops[x.string].doubles.length > 0"
                      data-toggle="modal" :data-target="'#status-modal-'+idx">Дубли
              </button>
              <button
                  class="btn btn-sm btn-danger btn-block" data-toggle="modal" :data-target="'#unassigned-modal-'+idx"
                  v-if="assignedShops[x.string].unassigned.length > 0"
              >
                Не назначено({{ assignedShops[x.string].unassigned.length }})
              </button>
              <div class="modal fade" :id="'unassigned-modal-'+idx" tabindex="-1" role="dialog"
                   :aria-labelledby="'unassigned-modal-lbl-'+idx" aria-hidden="true">
                <div class="modal-dialog" role="document">
                  <div class="modal-content">
                    <div class="modal-header">
                      <h5 class="modal-title" :id="'#unassigned-modal-lbl-'+idx">Не назначено на {{ x.text }}</h5>
                      <button type="button" class="close" data-dismiss="modal" aria-label="Close">
                        <span aria-hidden="true">&times;</span>
                      </button>
                    </div>
                    <div class="modal-body text-left">
                      <ul>
                        <li v-for="shop in assignedShops[x.string].unassigned" :key="shop.id">
                          <a data-toggle="collapse" :href="'#collapse-' + idx + '-' + shop.id"
                             role="button" aria-expanded="false"
                             :aria-controls="'#collapse-' + idx + '-' + shop.id">{{ formatSort(shop.sort) }} -
                            {{ shop.name }}
                          </a>
                          <div class="collapse" :id="'collapse-' + idx + '-' + shop.id">
                            <div v-for="(user, ids) in availableUsers(shop)" :key="ids">{{ user.username }}<span
                                v-if="ids<availableUsers(shop).length">, </span></div>
                          </div>
                        </li>
                      </ul>

                    </div>
                  </div>
                </div>

              </div>
              <div class="modal fade" :id="'status-modal-'+idx" tabindex="-1" role="dialog"
                   :aria-labelledby="'status-modal-lbl-'+idx" aria-hidden="true">
                <div class="modal-dialog" role="document">
                  <div class="modal-content">
                    <div class="modal-header">
                      <h5 class="modal-title" :id="'#status-modal-lbl-'+idx">Статус на {{ x.text }}</h5>
                      <button type="button" class="close" data-dismiss="modal" aria-label="Close">
                        <span aria-hidden="true">&times;</span>
                      </button>
                    </div>
                    <div class="modal-body text-left">
                      <div v-if="assignedShops[x.string].doubles.length > 0">
                        <h5 class="text-danger">Дублирующиеся мастерские</h5>
                        <ul>
                          <li v-for="(d, dj) in assignedShops[x.string].doubles" :key="dj">
                            <h6 v-text="d.shop.name"></h6>
                            <div v-for="(du, duj) in d.users" :key="duj">
                              {{ du.username }}

                            </div>
                          </li>
                        </ul>
                      </div>
                    </div>
                    <div class="modal-footer">
                      <button type="button" class="btn btn-secondary" data-dismiss="modal">Закрыть</button>
                      <button type="button" class="btn btn-primary" @click="addUser()">Добавить</button>
                    </div>
                  </div>
                </div>
              </div>
            </th>
          </tr>
          </thead>
          <tbody v-if="showRows">
          <tr v-for="(x, num) in schedule.users" :key="x.id" :class="(user.id === x.id)?'currentUser':''">
            <td v-text="num+1"></td>
            <td v-text="x.username"></td>
            <td v-for="(r, _i) in x.assign" :key="_i">
              <div class="form-group mb-0">
                <select v-model="r.shop_id" class="form-control form-control-sm"
                        v-if="user.gids.indexOf(1) !== -1">
                  <option :value="null">Не назначено</option>
                  <option v-for="(s, _j) in shop_options(x.shops)" :key="_j"
                          :value="s.id" v-text="formatSort(s.sort) + ' - ' + s.name"
                          :disabled="(assignedShops[r.date].assigned.indexOf(s.id+'') !== -1 && r.shop_id +'' !== s.id + '') ? true:false"

                  ></option>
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
import * as _ from 'lodash'

let cities = JSON.parse(document.getElementById('cities').innerText)
cities.forEach(function (c) {
  if (c.id !== 1) {
    c.active = false;
  }
})
let prevMonday = new Date();
prevMonday.setDate(prevMonday.getDate() - (prevMonday.getDay() + 6) % 7);

export default {
  name: 'WorkSchedule',
  data() {
    return {
      dateFrom: moment(prevMonday).format('YYYY-MM-DD'),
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
    formatSort(n) {
      return n
    },
    shop_options(ids) {
      let options = []
      for (let c = 0; c < ids.length; c++) {
        if (this.schedule.shop_x[ids[c]] !== undefined) {
          options.push(this.schedule.shop_x[ids[c]])
        }
      }

      function cmp(a, b) {
        if (a.sort < b.sort) {
          return -1
        }
        if (a.sort > b.sort) {
          return 1
        }
        return 0
      }

      return options.sort(cmp)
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
      let dateTo = moment(this.dateTo).format('YYYY-MM-DD')
      let dateFrom = moment(this.dateFrom).format('YYYY-MM-DD')
      return `/api/work-schedule/?dateFrom=${dateFrom}&dateTo=${dateTo}&cities=${cities}`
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

    },
    availableUsers(shop) {
      let res = []
      this.schedule.users.forEach(function (u) {
        if (u.shops.indexOf(parseInt(shop.id)) !== -1) {
          res.push(u)
        }
      })
      return res
    }

  },


  computed: {
    assignedShops() {
      let res = {}
      let self = this
      self.schedule.dates.forEach(function (d) {
        res[d.string] = {
          shopByUser: {},
          userByShop: {},
          unassigned: [],
          doubles: [],
          assigned: []
        }
      })
      self.schedule.users.forEach(function (u) {
        if (!u.assign) {
          return
        }
        u.assign.forEach(function (a) {
          if (!res[a.date]) {
            return
          }
          if (res[a.date].shopByUser[u.id] === undefined && a.shop_id !== null && a.shop_id > 0) {
            res[a.date].shopByUser[u.id] = []
          }
          if (a.shop_id !== null && a.shop_id > 0) {
            res[a.date].shopByUser[u.id].push(a.shop_id)
          }
          if (res[a.date].userByShop[a.shop_id] === undefined && a.shop_id !== null && a.shop_id > 0) {
            res[a.date].userByShop[a.shop_id] = []
          }
          if (a.shop_id !== null && a.shop_id > 0) {
            res[a.date].userByShop[a.shop_id].push(u.id)
          }
        })
      })
      Object.keys(res).forEach(function (k) {
        Object.keys(res[k].userByShop).forEach(function (sk) {
          if (self.schedule.shop_x[sk] === undefined) {
            return
          }
          if (res[k].userByShop[sk].length > 1) {
            if (self.schedule.shop_x[sk] === undefined) {
              return
            }
            let _r = {
              shop: self.schedule.shop_x[sk],
              users: []
            }
            res[k].userByShop[sk].forEach(function (uid) {
              if (self.schedule.users_x[uid] === undefined) {
                return
              }
              _r.users.push(self.schedule.users_x[uid])
            })
            res[k].doubles.push(_r)
          }
        })
        let shops = Object.keys(res[k].userByShop)
        let allShops = Object.keys(self.schedule.shop_x)
        let unassignedSIDs = _.difference(allShops, shops)
        unassignedSIDs.forEach(function (s) {
          res[k].unassigned.push(self.schedule.shop_x[s])
        })
        res[k].assigned = shops
      })

      return res
    },


  }

}
</script>

<style scoped>
.tbl-scroll {
  max-width: 100%;
  overflow-x: visible;
}

.rest {
  color: #721c24;
}

.currentUser td {
  background-color: yellow;
}

option.busy {
  background-color: #721c24;
}

.table td, .table th {
  padding-right: 10px;
}

</style>
