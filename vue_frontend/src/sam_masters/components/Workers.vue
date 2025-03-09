<template>
  <div class="container-fluid">
    <div class="row">
      <div class="col-12">
        <ul class="nav nav-tabs">
          <li class="nav-item">
            <a class="nav-link active" data-toggle="tab" href="#workers">Сотрудники</a>
          </li>
          <li class="nav-item">
            <a class="nav-link" data-toggle="tab" href="#positions">Должности</a>
          </li>
          <li class="nav-item">
            <a class="nav-link" data-toggle="tab" href="#qwe">Города</a>
          </li>
        </ul>
        <div class="tab-content mt-5">
          <div id="workers" role="tabpanel" class="tab-pane active">
            <div class="row mb-2">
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
              <div class="col-9 text-right">
                <button class="btn btn-info" data-toggle="modal" data-target="#add-worker-modal">+&nbsp;Добавить
                </button>
                <div class="modal fade" id="add-worker-modal" tabindex="-1" role="dialog"
                     aria-labelledby="add-worker-modal-lbl"
                     aria-hidden="true">
                  <div class="modal-dialog" role="document">
                    <div class="modal-content">
                      <div class="modal-header">
                        <h5 class="modal-title" id="add-worker-modal-lbl">Добавить сотрудника</h5>
                        <button type="button" class="close" data-dismiss="modal" aria-label="Close">
                          <span aria-hidden="true">&times;</span>
                        </button>
                      </div>
                      <div class="modal-body text-left">
                        <div class="form-group">
                          <label>ФИО</label>
                          <input type="text" class="form-control" v-model="newUser.username">
                        </div>
                        <div class="form-group">
                          <label>Телефон</label>
                          <input type="text" class="form-control" v-model="newUser.phone">
                        </div>
                      </div>
                      <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-dismiss="modal">Закрыть</button>
                        <button type="button" class="btn btn-primary" @click="addUser()">Добавить</button>
                      </div>
                    </div>
                  </div>
                </div>

              </div>
            </div>
            <div class="row mb-2">
              <div class="col-3 form-group">
                <label>Фильтр по состоянию</label>
                <select v-model="filterState" class="form-control" @change="init()">
                  <option value="0">Активные и неактивные</option>
                  <option value="1">Активные</option>
                  <option value="2">Неактивные</option>
                </select>
              </div>
            </div>
            <div class="row">
              <div class="col-12">
                <table class="table table-responsive table-sm" id="main_table">
                  <thead class="">
                  <tr>
                    <th>№</th>
                    <th>Сотрудник</th>
                    <th>Должность</th>
                    <th>Город</th>
                    <th>Телефон</th>
                    <th>Доступные мастерские</th>
                    <th>Активен</th>
                    <th>Табель</th>
                    <th></th>
                  </tr>
                  </thead>
                  <tbody class="">
                  <tr v-for="(u, idx) in workers" :key="u.id">
                    <td>{{ idx + 1 }}</td>
                    <td style="width: 250px; min-width: 180px">
                      <input class="form-control input-small input-wide input-sm" v-model="u.username"
                             style="width: 100%">
                    </td>
                    <td class="form-group" style="width: 150px; min-width: 150px">
                      <select class="form-control input-small input-sm" v-model="u.position" style="width: 100%">
                        <option :value="null"></option>
                        <option v-for="p in positions" :key="p.id" :value="p.id" v-text="p.name"></option>
                      </select>
                    </td>
                    <td class="form-group" style="width: 140px; min-width: 140px">
                      <select class="form-control input-small input-sm" v-model="u.city" style="width: 100%">
                        <option></option>
                        <option v-for="c in cities" :key="c.id" :value="c.id" v-text="c.name"></option>
                      </select>
                    </td>

                    <td class="form-group" style="min-width: 110px; width: 110px">
                      <input class="form-control input-small input-phone input-sm" v-model="u.phone"
                             style="width: 100%">
                    </td>
                    <td style="min-width: 120px;">
                      <button class="btn btn-outline-secondary btn-sm text-left text-nowrap"
                              style="width: 100%; font-size: 0.8rem;"
                              data-toggle="modal" :data-target='"#modal-" + u.id'
                      >Мастерские ({{ u.shops.length }})
                      </button>
                      <div class="modal fade" :id="'modal-' + u.id" tabindex="-1"
                           role="dialog" aria-labelledby="exampleModalLabel" aria-hidden="true">
                        <div class="modal-dialog modal-xl" role="document">
                          <div class="modal-content">
                            <div class="modal-header">
                              <h5 class="modal-title" id="exampleModalLabel">Мастерские для {{ u.username }}</h5>
                              <button type="button" class="close" data-dismiss="modal" aria-label="Закрыть">
                                <span aria-hidden="true">&times;</span>
                              </button>
                            </div>
                            <div class="modal-body">
                              <div class="row">
                                <div class="col-12">
                                  <button class="btn btn-sm btn-outline-secondary" @click="checkShops(u, 0)">Отметить
                                    все
                                  </button>
                                  &nbsp;
                                  <button class="btn btn-sm btn-outline-secondary" @click="checkShops(u, 1)">Отметить
                                    все в городе
                                  </button>
                                  &nbsp;
                                  <button class="btn btn-sm btn-outline-secondary" @click="checkShops(u, -1)">Снять
                                    отметку
                                  </button>

                                </div>
                              </div>
                              <div class="row">
                                <div class="col-6">
                                  <div class="form-check" v-for="s in minskShops" :key="s.id">
                                    <input class="form-check-input" :value="s.id"
                                           type="checkbox" :id="`cb-${s.id}-${u.id}`" v-model="u.shops">
                                    <label class="form-check-label" :for="`cb-${s.id}-${u.id}`"
                                           v-text="s.sort + '-' + s.name"></label>
                                  </div>
                                </div>
                                <div class="col-6">
                                  <div class="form-check" v-for="s in regionShop" :key="s.id">
                                    <input class="form-check-input" :value="s.id"
                                           type="checkbox" :id="`cb-${s.id}-${u.id}`" v-model="u.shops">
                                    <label class="form-check-label" :for="`cb-${s.id}-${u.id}`"
                                           v-text="s.sort + '-' + s.name"></label>
                                  </div>
                                </div>
                              </div>
                            </div>
                            <div class="modal-footer">
                              <button type="button" class="btn btn-secondary" data-dismiss="modal">Закрыть</button>
                            </div>
                          </div>
                        </div>
                      </div>
                    </td>
                    <td class="">
                      <div class="form-check">
                        <input class="form-check-input" v-model="u.is_active" type="checkbox">
                      </div>
                    </td>
                    <td class="">
                      <div class="form-check">
                        <input class="form-check-input" v-model="u.show_report" type="checkbox">
                      </div>
                    </td>
                    <td>
                      <button class="btn btn-sm btn-info" @click="saveWorker(u)" title="Сохранить">
                        <i class="fa-solid fa-floppy-disk"></i>
                      </button>
                    </td>
                  </tr>
                  </tbody>
                </table>

              </div>
            </div>
          </div>
          <div id="positions" role="tabpanel" class="tab-pane">
            <div class="row">
              <div class="col-9">
                <h4>Должности</h4>
              </div>
              <div class="col-3 text-right">
                <button data-toggle="modal" data-target="#add-position-modal" class="btn btn-info">+&nbsp;Добавить
                </button>
                <div class="modal fade" id="add-position-modal" tabindex="-1" role="dialog"
                     aria-labelledby="add-worker-modal-lbl"
                     aria-hidden="true">
                  <div class="modal-dialog" role="document">
                    <div class="modal-content">
                      <div class="modal-header">
                        <h5 class="modal-title" id="add-position-modal-lbl">Добавить должность</h5>
                        <button type="button" class="close" data-dismiss="modal" aria-label="Close">
                          <span aria-hidden="true">&times;</span>
                        </button>
                      </div>
                      <div class="modal-body text-left">
                        <div class="form-group">
                          <label>Название</label>
                          <input type="text" class="form-control" v-model="newPosition.name">
                        </div>
                      </div>
                      <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-dismiss="modal">Закрыть</button>
                        <button type="button" class="btn btn-primary" @click="addPosition()">Добавить</button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div class="row">
              <div class="col-12">
                <table class="table table-responsive">
                  <thead>
                  <tr>
                    <th>#</th>
                    <th>Наименование</th>
                    <th></th>
                  </tr>
                  </thead>
                  <tbody>
                  <tr v-for="(p, i) in positions" :key="p.id">
                    <td v-text="i+1"></td>
                    <td class="form-group">
                      <input type="text" v-model="p.name" class="form-control input-small">
                    </td>
                    <td class="btn-group-xs nowrap">
                      <button class="btn btn-xs btn-primary" @click="savePosition(p)">
                        <i class="fa-solid fa-floppy-disk"></i>
                      </button>
                      <button class="btn btn-xs btn-danger" @click="deletePosition(p)">
                        <i class="fa-solid fa-trash"></i>
                      </button>
                    </td>
                  </tr>
                  </tbody>
                </table>

              </div>
            </div>
          </div>
          <div id="qwe" class="tab-pane">
            <div class="row">
              <div class="col-9">
                <h4>Города</h4>
              </div>
              <div class="col-3 text-right">
                <button data-toggle="modal" data-target="#add-city-modal" class="btn btn-info">+&nbsp;Добавить</button>
                <div class="modal fade" id="add-city-modal" tabindex="-1" role="dialog"
                     aria-labelledby="add-worker-modal-lbl"
                     aria-hidden="true">
                  <div class="modal-dialog" role="document">
                    <div class="modal-content">
                      <div class="modal-header">
                        <h5 class="modal-title" id="add-city-modal-lbl">Добавить город</h5>
                        <button type="button" class="close" data-dismiss="modal" aria-label="Close">
                          <span aria-hidden="true">&times;</span>
                        </button>
                      </div>
                      <div class="modal-body text-left">
                        <div class="form-group">
                          <label>Название</label>
                          <input type="text" class="form-control" v-model="newCity.name">
                        </div>
                        <div class="form-group">
                          <label>Порядок</label>
                          <input type="number" class="form-control" v-model="newCity.ordering">
                        </div>
                      </div>
                      <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-dismiss="modal">Закрыть</button>
                        <button type="button" class="btn btn-primary" @click="addCity()">Добавить</button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div class="row">
              <div class="col-12">
                <table class="table table-responsive">
                  <thead>
                  <tr>
                    <th>#</th>
                    <th>Наименование</th>
                    <th>Порядок</th>
                    <th></th>
                  </tr>
                  </thead>
                  <tbody>
                  <tr v-for="(c, i) in cities" :key="c.id">
                    <td v-text="i+1"></td>
                    <td class="form-group">
                      <input type="text" v-model="c.name" class="form-control input-small">
                    </td>
                    <td class="form-group">
                      <input type="number" v-model="c.ordering" class="form-control input-small">
                    </td>
                    <td class="btn-group-xs nowrap">
                      <button class="btn btn-xs btn-primary" @click="saveCity(c)">
                        <i class="fa-solid fa-floppy-disk"></i>
                      </button>
                      <button class="btn btn-xs btn-danger" @click="deleteCity(c)">
                        <i class="fa-solid fa-trash"></i>
                      </button>
                    </td>
                  </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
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
// const currentShop = JSON.parse(document.getElementById('current-shop').innerText)
const allShops = JSON.parse(document.getElementById('all-shops').innerText)
let shopsX = {}
let appShops = []
allShops.forEach(function (s) {
  if (s.id > 0) {
    shopsX[s.id] = s
    appShops.push(s)
  }
})

let cities = JSON.parse(document.getElementById('cities').innerText)
cities.forEach(function (c) {
  if (c.id !== 1) {
    c.active = false;
  }
})

export default {
  name: 'Workers',
  data() {
    return {
      user: JSON.parse(document.getElementById('userData').innerText),
      workers: [],
      activeCities: [],
      shopsX: shopsX,
      appShops: appShops,
      cities: cities,
      newUser: {
        username: null,
        phone: null,
      },
      filterState: 0,
      minskOrRegion: '1',
      positions: [],
      newPosition: {
        name: null
      },
      newCity: {
        ordering: 0,
        name: null
      },

    }
  },
  components: {},
  mounted() {
    this.init()
  },
  methods: {
    init() {
      let self = this
      let url = '/api/workers/?task=edit&cities=' + self.activeCities.join(',')
      let filter = parseInt(self.filterState)
      if (filter === 1) {
        url += '&state=1'
      } else if (filter === 2) {
        url += '&state=2'
      }
      axios.get(url).then(function (resp) {
        self.workers = resp.data
      }).catch(function (err) {
        console.log(err)
      })

      self.getPositions();
    },
    getCities() {
      let self = this
      axios.get('/api/city/').then(function (resp) {
        self.cities = resp.data
      }).catch(function (err) {
        console.log(err)
      })
    },
    addCity() {
      let self = this
      axios.put('/api/city/', self.newPosition).then(function () {
        alert('Город добавлен')
        document.querySelector(".modal-backdrop").style.display = "none"
        document.getElementById("add-city-modal").style.display = "none"
        document.getElementById("add-city-modal").classList.remove("show")
        self.getCities()
      })
    },
    saveCity(c) {
      let self = this
      axios.post(`/api/city/${c.id}`, c).then(function () {
        alert('Город сохранен')
        self.getCities()
      }).catch(function (err) {
        console.log(err);
      })
    },
    deleteCity(c) {
      let self = this
      axios.delete(`/api/city/${c.id}`).then(function () {
        self.getCities()
        alert('Город удален')
      }).catch(function (err) {
        console.log(err);
      })
    },
    getPositions() {
      let self = this
      axios.get('/api/position/').then(function (resp) {
        self.positions = resp.data
      }).catch(function (err) {
        console.log(err)
      })
    },
    saveWorker(worker) {
      let self = this
      axios.post(`/api/workers/${worker.id}/update/`, worker).then(function (resp) {
        console.log(resp.data)
        self.init()
        alert(`Мастер ${worker.username} сохранен`)
      }).catch(function (err) {
        console.log(err)
      })
    },
    addUser() {
      let self = this
      axios.put('/api/workers/add/', self.newUser).then(function (resp) {
        console.log(resp.data)
        self.newUser = {
          username: null,
          phone: null,
        }
        document.querySelector(".modal-backdrop").style.display = "none"
        document.getElementById("add-worker-modal").style.display = "none"
        document.getElementById("add-worker-modal").classList.remove("show")
        self.init()

      }).catch(function () {
        self.init()
      })
    },
    deletePosition(p) {
      let self = this
      axios.delete(`/api/position/${p.id}/`).then(function () {
        self.getPositions();
        alert('Должность удалена')
      })
    },
    addPosition() {
      let self = this
      axios.put('/api/position/', self.newPosition).then(function () {
        self.getPositions()
        document.querySelector(".modal-backdrop").style.display = "none"
        document.getElementById("add-position-modal").style.display = "none"
        document.getElementById("add-position-modal").classList.remove("show")
        self.newPosition = {name: null}
        alert('Должность создана')
      }).catch(function (err) {
        console.log(err);
      })
    },
    savePosition(p) {
      axios.post(`/api/position/${p.id}/`, p).then(function () {
        self.getPositions();
        alert('Должность сохранена')
      }).catch(function (err) {
        console.log(err)
      })
    },
    checkShops(user, type) {
      if (type === -1) {
        user.shops = []
      } else if (type === 0) {
        user.shops = []
        this.appShops.forEach(function (s) {
          user.shops.push(s.id)
        })
      } else if (type === 1) {
        // user.shops = []
        this.appShops.forEach(function (s) {
          if (s.city_id === user.city) {
            user.shops.push(s.id)
          }
        })
      }
    },
    changeCities(val) {

      let self = this;
      self.minskOrRegion = val;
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
      self.init()
    },
  },
  computed: {
    assignedShops() {
      let res = {}
      return res
    },
    minskShops() {
      let res = []
      this.appShops.forEach(function (s) {
        if (s.city_id === 1) {
          res.push(s)
        }
      })
      return res
    },
    regionShop() {
      let res = []
      this.appShops.forEach(function (s) {
        if (s.city_id !== 1) {
          res.push(s)
        }
      })
      return res
    }
  }
}
</script>

<style scoped>
.input-small {
  /*font-size: 0.8rem;*/
  line-height: 1.2rem;
  height: calc(1.5em + 0.15rem + 2px);
  padding: 0.175rem 0.75rem;
}

.input-wide {
  width: 24rem;
}

.input-phone {
  width: 9rem;
}

#main_table input, #main_table select {
  max-height: 22px;
  border-radius: 0;
  border: None;
}

.form-check-input {
  margin-top: .2rem;
}
</style>
