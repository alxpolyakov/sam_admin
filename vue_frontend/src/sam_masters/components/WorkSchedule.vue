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
                    style=""
                    @click="getSchedule(true)">
              <i class="fa fa-refresh align-content-center" aria-hidden="true"></i>
            </button>
          </div>

          <!--start Кнопки для переключения недель -->
          <div class="d-inline-flex">
            <div class="list-group-item p-1 ml-0">
              <button class="btn btn-info btn-z"
                      title="Назад"
                      @click="changeWeek(-1)">
                <i class="fa fa-arrow-left" aria-hidden="true"></i>
              </button>
            </div>
            <div class="list-group-item p-1 ml-0">
              <button class="btn btn-info btn-z"
                      title="Вперед"
                      @click="changeWeek(1)">
                <i class="fa fa-arrow-right" aria-hidden="true"></i>
              </button>
            </div>

          </div>
          <!--end Кнопки для переключения недель -->

        </div>

        <div class="d-inline-flex">
          <div class="d-inline-flex">

            <div class="list-group-item p-1 ml-3">
              <div class="btn-group btn-group-toggle" data-toggle="buttons">
                <label class="btn btn-outline-info btn-z"
                       @click="minskOrRegion = 1"
                       for="minskOrRegion1"
                       title="Только Минск">
                  Минск
                  <input type="radio"
                         v-model.lazy="minskOrRegion"
                         :value="1"
                         :name="'minskOrRegion'"
                         id="minskOrRegion1">
                </label>
                <label class="btn btn-outline-info btn-z"
                       @click="minskOrRegion = 0"
                       title="Только регионы"
                       for="minskOrRegion2">
                  Регионы
                  <input type="radio"
                         v-model.lazy="minskOrRegion"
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
                    title="Все города, кроме Минска"
                    v-model.lazy="selectedCity"
                    name="selected_city"
                    @change="getSchedule(true)">
              <option value="">Все регионы</option>

              <option v-for="city in cities.filter(c => !c.is_capital)"
                      :key="city.id"
                      :value="city.id">
                {{ city.name }}

              </option>
            </select>
          </div>

          <div class="list-group-item p-1 ml-3">
            <div class="text-right" v-if="user.gids.indexOf(1)!==-1">
              <button class=" btn btn-info btn-z d-inline-flex"
                      title="Сохранить все изменения"
                      @click="save()">
                <i class="fa-solid fa-floppy-disk align-content-center"></i>
                &nbsp;Сохранить
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div class="" style="display: none" v-if="showCities">
      <div class="col-12 form-group">
        <div class="form-check form-check-inline" v-for="x in cities" :key="x.id">
          <input class="form-check-input"
                 type="checkbox"
                 name="city"
                 :id="'city-'+x.id"
                 :value="x.id"
                 v-model.lazy="x.active"
                 @change="getSchedule()"
          >
          <label class="form-check-label" :for="'city-'+x.id">{{ x.name }}</label>
        </div>
      </div>
    </div>

    <div class="">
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
                      @click="openModal('status-modal-' + idx)">Дубли
              </button>
              <button
                  style="font-size: 13px"
                  class="btn btn-sm btn-danger btn-block text-left"
                  @click="openModal('unassigned-modal-' + idx)"
                  v-if="assignedShops[x.string].unassigned.length > 0">
                Не назначено({{ assignedShops[x.string].unassigned.length }})
              </button>
            </th>
          </tr>
          </thead>
          <tbody v-if="showRows">
          <tr v-for="(x, num) in schedule.users" :key="x.id" :class="(user.id === x.id)?'currentUser':''">
            <td v-text="num+1" class="sticky-first-col" style="width: 20px"></td>
            <td class="sticky-second-col" style="width: 120px">
              <TruncatedText :fullString="x.username" :maxLength="14"/>
            </td>
            <td v-for="(r, _i) in x.assign" :key="_i">
              <div class="form-group mb-0">
                <select v-model.lazy="r.shop_id"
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

    <!-- Модальные окна -->
    <div v-for="(x, idx) in schedule.dates" :key="idx">
      <!-- Модальное окно для дублей -->
      <div class="modal"
           :class="{ 'show': activeModal === 'status-modal-' + idx }"
           @click.self="closeModal"
           v-if="activeModal === 'status-modal-' + idx">
        <div class="modal-dialog" role="document">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">Статус на {{ x.text }}</h5>
              <button type="button" class="close" @click="closeModal">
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
              <button type="button" class="btn btn-secondary" @click="closeModal">Закрыть</button>
            </div>
          </div>
        </div>
      </div>

      <!-- Модальное окно для не назначенных -->
      <div class="modal"
           :class="{ 'show': activeModal === 'unassigned-modal-' + idx }"
           @click.self="closeModal"
           v-if="activeModal === 'unassigned-modal-' + idx">
        <div class="modal-dialog" role="document">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">Не назначено на {{ x.text }}</h5>
              <button type="button" class="close" @click="closeModal">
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
      originalSchedule: {}, // Храним исходные данные
      hasChanges: false, // Флаг наличия изменений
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
      selectedCity: '',
      activeModal: null, // Текущее активное модальное окно
    }
  },
  mounted() {
    this.getSchedule(true)
  },
  watch: {
    minskOrRegion() {
      this.getSchedule(true);
    },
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
      await axios.get(self.apiURL()).then(function (resp) {
        self.schedule = resp.data;
        self.originalSchedule = JSON.parse(JSON.stringify(resp.data)); // Сохраняем исходные данные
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

      if (dateToMoment.diff(dateFromMoment, 'days') > 7) {
        this.$awn.warning("Диапазон дат не может превышать одну неделю");
        return false;
      }

      return true;
    },

    getChanges() {
      let changes = [];
      this.schedule.users.forEach((user, userIndex) => {
        user.assign.forEach((assign, assignIndex) => {
          let originalAssign = this.originalSchedule.users[userIndex].assign[assignIndex];
          if (assign.shop_id !== originalAssign.shop_id) {
            changes.push({
              user_id: user.id,
              date: assign.date,
              shop_id: assign.shop_id
            });
          }
        });
      });
      return changes;
    },
    changeWeek(direction) {
      this.dateFrom = moment(this.dateFrom).add(7 * direction, 'days').format('YYYY-MM-DD');
      this.dateTo = moment(this.dateTo).add(7 * direction, 'days').format('YYYY-MM-DD');
      this.getSchedule(true); // Перезагружаем расписание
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
      let self = this;
      let changes = this.getChanges(); // Получаем изменения
      if (changes.length === 0) {
        this.$awn.info("Нет изменений для сохранения");
        return;
      }
      NProgress.start();
      await axios.post(self.apiURL(), changes).then(function (resp) {
        console.log(resp);
        NProgress.done();
        self.$awn.success(resp.data.message);
        self.schedule = resp.data;
        self.originalSchedule = JSON.parse(JSON.stringify(resp.data)); // Обновляем исходные данные
      }).catch(function (err) {
        console.log(err);
        self.$awn.success(err.response.data.message);
      });
    },
    apiURL() {
      let dateTo = moment(this.dateTo).format('YYYY-MM-DD');
      let dateFrom = moment(this.dateFrom).format('YYYY-MM-DD');
      let url = `/api/work-schedule/?dateFrom=${dateFrom}&dateTo=${dateTo}`;
      if (this.minskOrRegion === 1) {
        url += `&is_capital=true`;
      } else {
        if (this.selectedCity) {
          url += `&city_id=${this.selectedCity}`;
        } else {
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
    },
    openModal(modalId) {
      this.activeModal = modalId;
    },
    closeModal() {
      this.activeModal = null;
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

table {
  min-width: 1000px; /* Минимальная ширина таблицы */
}

.tbl-scroll {
  width: 100%;
  overflow-x: auto; /* Восстанавливаем горизонтальную прокрутку */
  overflow-y: auto; /* Добавляем вертикальную прокрутку */
  max-height: 75vh; /* Ограничиваем высоту таблицы */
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
  font-size: 13px;
  padding: 0;
  margin: 0;
  border-radius: 5px;
}

td select {
  font-size: 12px;
  padding: 0;
  margin: 0;
  border-radius: 0;
  height: 20px;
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
  z-index: 1;
}

/* Фиксация второй колонки */
.sticky-second-col {
  position: sticky;
  left: 22px; /* Ширина первой колонки */
  background-color: white; /* Цвет фона, чтобы текст не просвечивал */
  z-index: 1;
}

/* Фиксация верхнего ряда */
.table thead th {
  position: sticky;
  top: 1px;
  background-color: white; /* Цвет фона, чтобы текст не просвечивал */
  z-index: 2;
}

.modal {
  display: none;
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.5);
  z-index: 1050;
}

.modal.show {
  display: block;
}

.modal-dialog {

  position: relative;
  top: 3%;
  transform: translateY(-50%);
  margin: 0 auto;
  width: 80%;
  max-width: 600px;
}

.modal-content {
  max-height: 95vh;
  overflow-y: auto;
  background-color: white;
  border-radius: 5px;
  padding: 10px;
  font-size: 13px;
}

.modal-header {
  border-bottom: 1px solid #ddd;
  padding-bottom: 5px;
  margin-bottom: 5px;
  z-index: 5;
}

.modal-footer {
  border-top: 1px solid #ddd;
  padding-top: 10px;
  margin-top: 10px;
}
</style>