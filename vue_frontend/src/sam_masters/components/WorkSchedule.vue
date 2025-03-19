<template>
  <div class="container-fluid">
    <div class="row">
      <div class="list-group list-group-horizontal-sm">
        <div class="d-inline-flex">
          <div class="list-group-item p-1 ml-3">
            <input type="date"
                   name="date_from"
                   class="form-control input-sm"
                   v-model="dateFrom">
          </div>
          <div class="list-group-item p-1 ml-0">
            <input type="date"
                   class="form-control input-sm"
                   name="date_to"
                   v-model="dateTo">
          </div>
          <div class="list-group-item p-1 ml-0">
            <button class="btn btn-info btn-z" style="" @click="getSchedule(true)">
              <i class="fa fa-refresh align-content-center" aria-hidden="true"></i>
            </button>
          </div>
        </div>
        <div class="d-inline-flex">
          <div class="d-inline-flex">
            <div class="list-group-item p-1 ml-3">
              <div class="btn-group btn-group-toggle" data-toggle="buttons">
                <label class="btn btn-outline-info btn-z" @click="minskOrRegion = 1" for="minskOrRegion1">
                  Минск
                  <input type="radio"
                         v-model="minskOrRegion"
                         :value="1"
                         :name="'minskOrRegion'"
                         id="minskOrRegion1">
                </label>
                <label class="btn btn-outline-info btn-z" @click="minskOrRegion = 0" for="minskOrRegion2">
                  Регионы
                  <input type="radio"
                         v-model="minskOrRegion"
                         :value="0"
                         id="minskOrRegion2"
                         :name="'minskOrRegion'">
                </label>
              </div>
            </div>
          </div>

          <!-- Выпадающий список с городами -->
          <div class="list-group-item p-1 ml-0" v-if="minskOrRegion === 0">
            <select class="form-control form-control-sm"
                    v-model="selectedCity"
                    name="selected_city"
                    @change="getSchedule(true)">
              <option value="">Все регионы</option>
              <option v-for="city in cities" :key="city.id" :value="city.id">{{ city.name }}</option>
            </select>
          </div>

          <div class="list-group-item p-1 ml-3">
            <div class="text-right" v-if="user.gids.indexOf(1)!==-1">
              <button class=" btn btn-info btn-z d-inline-flex" @click="save()"><i
                  class="fa-solid fa-floppy-disk align-content-center"></i>&nbsp;Сохранить
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div class="row" style="display: none" v-if="showCities">
      <div class="col-12 form-group">
        <div class="form-check form-check-inline" v-for="x in cities" :key="x.id">
          <input class="form-check-input"
                 type="checkbox"
                 name="city"
                 :id="'city-'+x.id"
                 :value="x.id"
                 v-model="x.active"
                 @change="getSchedule()"
          >
          <label class="form-check-label" :for="'city-'+x.id">{{ x.name }}</label>
        </div>

      </div>
    </div>

    <div class="row" v-if="message">
      <div class="col-12">

      </div>
    </div>

    <div class="row">
      <div class="tbl-scroll mt-2 table-responsive">
        <table class="table table-striped table-sm"
               v-if="Object.keys(schedule).length">
          <thead>
          <tr>
            <th class="align-content-center">№</th>
            <th class="align-content-center">Сотрудник/Мастерская</th>
            <th v-for="(x, idx) in schedule.dates"
                :key="idx">
              <div v-text="x.text" :class="(x.dow === 0 || x.dow === 6)?'rest':''"></div>

              <button class="btn btn-sm btn-block btn-primary"
                      v-if="assignedShops[x.string].doubles.length > 0"
                      data-toggle="modal" :data-target="'#status-modal-'+idx">Дубли
              </button>

              <button
                  style="font-size: 13px"
                  class="btn btn-sm btn-danger btn-block text-left"
                  data-toggle="modal"
                  :data-target="'#unassigned-modal-'+idx"
                  v-if="assignedShops[x.string].unassigned.length > 0">
                Не назначено({{ assignedShops[x.string].unassigned.length }})
              </button>

              <!--start модальное окно не выбранных мастерских-->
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
                             :aria-controls="'#collapse-' + idx + '-' + shop.id">
                            {{ formatSort(shop.sort) }} - {{ shop.name }}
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
              <!--end модальное окно не выбранных мастерских-->

              <!--start модальное окно дублирующих мастерских-->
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
              <!--end модальное окно дублирующих мастерских-->

            </th>
          </tr>
          </thead>
          <tbody v-if="showRows">
          <tr v-for="(x, num) in schedule.users" :key="x.id" :class="(user.id === x.id)?'currentUser':''">
            <td v-text="num+1" class="sticky-first-col" style="width: 20px"></td>
            <td class="sticky-second-col">
              <TruncatedText :fullString="x.username" :maxLength="14"/>
            </td>
            <td v-for="(r, _i) in x.assign" :key="_i">
              <div class="form-group mb-0">
                <select v-model="r.shop_id"
                        name="shop_id"
                        class="form-control form-control-sm"
                        v-if="user.gids.indexOf(1) !== -1">
                  <option :value="null"></option>
                  <option v-for="(s, _j) in shop_options(x.shops)"
                          :key="_j"
                          :value="s.id" v-text="formatSort(s.sort) + ' - ' + s.name"
                          :disabled="(assignedShops[r.date].assigned.indexOf(s.id+'') !== -1 && r.shop_id +'' !== s.id + '')"
                          :class="{ 'strikethrough': (assignedShops[r.date].assigned.indexOf(s.id+'') !== -1 && r.shop_id +'' !== s.id + '') }"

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
import NProgress from 'nprogress';
import 'nprogress/nprogress.css';
import TruncatedText from "../components/snippets/TruncaterdText.vue";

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
  components: {
    TruncatedText,
  },
  data() {
    return {
      dateFrom: moment(prevMonday).format('YYYY-MM-DD'),
      dateTo: moment(prevMonday).add(6, 'days').format('YYYY-MM-DD'),
      schedule: {},
      cities: cities,
      is_capital: true,
      minskOrRegion: 1,
      showRows: true,
      message: null,
      user: JSON.parse(document.getElementById('userData').innerText),
      showCities: true,
      activeCities: [1],
      selectedCity: ''

    }
  },
  mounted() {
    this.getSchedule(true)

  },
  watch: {
    minskOrRegion() {
      // При переключении просто обновляем данные, не сбрасывая selectedCity
      this.getSchedule(true);
    }
  },

  methods: {
    async getSchedule(reset) {
      NProgress.start();
      let self = this;
      if (reset) {
        this.message = null;
      }
      self.showRows = false
      await axios.get(self.apiURL()).then(function (resp) {
        self.schedule = resp.data
        NProgress.done();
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

    async save() {
      NProgress.start();
      let postData = []
      let self = this
      self.schedule.users.forEach(function (user) {
        user.assign.forEach(function (assign) {
          postData.push(assign)
        })
      })
      await axios.post(self.apiURL(), postData).then(function (resp) {
        console.log(resp)
        NProgress.done();
        self.message = resp.data.message
        self.$awn.success(self.message);
        self.schedule = resp.data
        // self.getSchedule(false);

      }).catch(function (err) {
        console.log(err)
      })
    },

    apiURL() {
      let dateTo = moment(this.dateTo).format('YYYY-MM-DD');
      let dateFrom = moment(this.dateFrom).format('YYYY-MM-DD');

      // Начинаем формировать URL с обязательных параметров
      let url = `/api/work-schedule/?dateFrom=${dateFrom}&dateTo=${dateTo}`;

      if (this.minskOrRegion === 1) {
        // Если выбран Минск, добавляем is_capital=true и игнорируем city_id
        url += `&is_capital=true`;
      } else {
        // Если выбран режим "Регионы"
        if (this.selectedCity) {
          // Если выбран город, добавляем city_id и исключаем is_capital
          url += `&city_id=${this.selectedCity}`;
        } else {
          // Если город не выбран, добавляем is_capital=false
          url += `&is_capital=false`;
        }
      }

      return url;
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

      // Получаем список магазинов с доступными пользователями
      const filteredShops = Object.keys(self.schedule.shop_x).filter(sid => {
        const shop = self.schedule.shop_x[sid]
        return self.availableUsers(shop).length > 0
      })

      self.schedule.users.forEach(function (u) {
        if (!u.assign) return
        u.assign.forEach(function (a) {
          if (!res[a.date]) return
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
          if (self.schedule.shop_x[sk] === undefined) return
          if (res[k].userByShop[sk].length > 1) {
            let _r = {
              shop: self.schedule.shop_x[sk],
              users: []
            }
            res[k].userByShop[sk].forEach(function (uid) {
              if (self.schedule.users_x[uid] === undefined) return
              _r.users.push(self.schedule.users_x[uid])
            })
            res[k].doubles.push(_r)
          }
        })

        let shops = Object.keys(res[k].userByShop)
        // Используем отфильтрованные магазины вместо всех
        let unassignedSIDs = _.difference(filteredShops, shops)

        unassignedSIDs.forEach(function (s) {
          res[k].unassigned.push(self.schedule.shop_x[s])
        })
        res[k].assigned = shops
      })

      return res
    }
  }
}
</script>

<style scoped>
.tbl-scroll {
  max-width: 100%;
  overflow-x: auto; /* Восстанавливаем горизонтальную прокрутку */
  overflow-y: auto; /* Добавляем вертикальную прокрутку */
  max-height: 80vh; /* Ограничиваем высоту таблицы */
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


select {
  font-size: 12px;
  padding: 0;
  margin: 0;
}

.list-group-item {
  border: 0;
}

.strikethrough {
  background: #f3e8b3;
  color: #a4a4a4;
  font-size: 11px;
}

/* Фиксация первой колонки */
.sticky-first-col {
  position: sticky;
  left: 1px;
  background-color: white; /* Цвет фона, чтобы текст не просвечивал */
  z-index: 2;
}

/* Фиксация второй колонки */
.sticky-second-col {
  position: static;
  left: 21px; /* Ширина первой колонки */
  background-color: white; /* Цвет фона, чтобы текст не просвечивал */
  z-index: 2;
}

/* Фиксация верхнего ряда */
.table thead th {
  position: static;
  top: 1px;
  background-color: white; /* Цвет фона, чтобы текст не просвечивал */
  z-index: 1;
}
</style>