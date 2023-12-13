<template>
  <div class="container">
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
        <button class="btn btn-info" data-toggle="modal" data-target="#add-worker-modal">+&nbsp;Добавить</button>
        <div class="modal fade" id="add-worker-modal" tabindex="-1" role="dialog" aria-labelledby="add-worker-modal-lbl"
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
        <table class="table table-responsive table-striped w-100">
          <thead class="w-100">
          <tr>
            <th>№</th>
            <th>Сотрудник</th>
            <th>Телефон</th>
            <th>Доступные мастерские</th>
            <th>Активен</th>
            <th>Табель</th>
            <th></th>
          </tr>
          </thead>
          <tbody class="w-100">
          <tr v-for="(u, idx) in workers" :key="u.id">
            <td v-text="idx"></td>
            <td>
              <input class="form-control input-small input-wide" v-model="u.username">
            </td>
            <td class="form-group">
              <input class="form-control input-small input-phone" v-model="u.phone">
            </td>
            <td>
              <button class="btn btn-outline-secondary btn-sm"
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
      minskOrRegion: '1'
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
      if (filter === 1){
        url += '&state=1'
      } else if (filter === 2){
        url += '&state=2'
      }
      axios.get(url).then(function (resp) {
        self.workers = resp.data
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
    minskShops(){
      let res = []
      this.appShops.forEach(function (s) {
        if(s.city_id===1){
          res.push(s)
        }
      })
      return res
    },
    regionShop(){
      let res = []
      this.appShops.forEach(function (s) {
        if(s.city_id!==1){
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
</style>
