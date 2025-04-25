<template>
  <div class="container-fluid">
    <div class="row">

      <div class="mb-2">
        <div class="list-group list-group-horizontal-sm">
          <div class="d-inline-flex">
            <!-- Добавленные кнопки переключения -->
            <div class="list-group-item p-1 ml-3">
              <div class="btn-group">

                <button
                    class="btn btn-outline-info btn-z"
                    :class="{ 'active': isCapitalFilter === 1 }"
                    @click="toggleCapitalFilter(1)"
                >
                  Минск
                </button>
                <button
                    class="btn btn-outline-info btn-z"
                    :class="{ 'active': isCapitalFilter === 0 }"
                    @click="toggleCapitalFilter(0)"
                >
                  Регионы
                </button>
                <button
                    class="btn btn-outline-info btn-z"
                    :class="{ 'active': isCapitalFilter === null }"
                    @click="toggleCapitalFilter(null)"
                >
                  Все
                </button>
              </div>
            </div>

            <div class="list-group-item p-1 ml-3">
              <button class="btn btn-info btn-z" data-toggle="modal" data-target="#add-shop-modal">
                +&nbsp;Добавить
              </button>
            </div>
            <div class="list-group-item p-1 ml-3">
              <button class="btn btn-info btn-z" @click="save()">
                <i class="fa-solid fa-floppy-disk"></i>&nbsp;Сохранить
              </button>
            </div>
          </div>
        </div>
      </div>

      <!--start модальное окно добавлениЯ мастерской-->
      <div class="col-6 text-right">
        <div class="modal fade" id="add-shop-modal" tabindex="-1" role="dialog" aria-labelledby="add-shop-modal-lbl"
             aria-hidden="true">
          <div class="modal-dialog" role="document">
            <div class="modal-content">
              <div class="modal-header">
                <h5 class="modal-title" id="add-shop-modal-lbl">Добавить мастерскую</h5>
                <button type="button" class="close" data-dismiss="modal" aria-label="Close">
                  <span aria-hidden="true">&times;</span>
                </button>
              </div>

              <div class="modal-body text-left" style="font-size: 14px">
                <div class="form-group">
                  <label>Название</label>
                  <input type="text" class="form-control input-sm" v-model="newShop.name">
                </div>
                <div class="">
                  <div class="form-group">
                    <label>Город</label>
                    <select class="form-control input-sm" v-model="newShop.city_id" style="font-size: 14px">
                      <option></option>
                      <option v-for="c in cities" :key="c.id" v-text="c.name" :value="c.id"></option>
                    </select>
                  </div>
                  <div class="form-group ">
                    <label>Создать город</label>
                    <input type="text" class="form-control input-sm" v-model="newShop.new_city">
                  </div>
                </div>
                <div class="">
                  <div class="form-group">
                    <label>Телефон для SMS</label>
                    <input type="text" class="form-control input-sm" v-model="newShop.phone">
                  </div>
                  <div class="form-group">
                    <label>Время открытия</label>
                    <input class="form-control input-sm" type="time" v-model="newShop.time_on">
                  </div>
                  <div class="form-group">
                    <label>Время закрытия</label>
                    <input class="form-control input-sm" type="time" v-model="newShop.time_off">
                  </div>
                </div>
              </div>
              <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-dismiss="modal">Закрыть</button>
                <button type="button" class="btn btn-primary" @click="addShop()">Добавить</button>
              </div>
            </div>
          </div>
        </div>
      </div>
      <!--end модальное окно добавления мастерской-->
    </div>

    <div class="">
      <div>
        <table class="table table-sm table-responsive" id="main_table">
          <thead>
          <tr>
            <th>#</th>
            <th>Мастерская</th>
            <th>Город</th>
            <th>Время открытия</th>
            <th>Время закрытия</th>
            <th>Телефон для SMS</th>
            <th>График работы</th>
          </tr>
          </thead>
          <tbody class="">
          <tr v-for="shop in realShops"
              :key="shop.id">
            <td class="form-group">
              <input class="form-control input-small input-sm"
                     v-model="shop.sort"
                     name="sort"
                     size="2">
            </td>
            <td class="form-group">
              <input class="form-control input-small input-sm"
                     v-model="shop.name"
                     name="name"
                     style="min-width: 25rem">
            </td>
            <td class="form-group">
              <select class="form-control input-small input-sm"
                      v-model="shop.city_id"
                      style="width: 100%">
                <option></option>
                <option v-for="c in cities"
                        :key="c.id"
                        :value="c.id"
                        v-text="c.name">

                </option>
              </select>
            </td>
            <td class="form-group">
              <input class="form-control input-small input-sm"
                     type="time"
                     name="time_on"
                     v-model="shop.time_on">
            </td>
            <td class="form-group">
              <input class="form-control input-small input-sm"
                     type="time"
                     name="time_off"
                     v-model="shop.time_off">
            </td>
            <td class="form-group">
              <input v-model="shop.phone"
                     size="5"
                     name="phone"
                     type="text"
                     class="form-control input-small input-sm"
                     required>
              <div class="text-danger small"
                   v-if="shop.errors && shop.errors.phone !== undefined">{{ shop.errors.phone[0] }}
              </div>
            </td>

            <td class="form-group">
              <input class=""
                     name="schedule"
                     type="checkbox"
                     v-model="shop.schedule">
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
// import MaskedInput from "vue-masked-input"

export default {
  name: 'Shops',
  data() {
    return {
      isCapitalFilter: 1,
      shops: allShops,
      user: JSON.parse(document.getElementById('userData').innerText),
      errors: [],
      shopsX: {},
      cities: JSON.parse(document.getElementById('cities').innerText),
      newShop: {
        name: null,
        city_id: null,
        phone: null,
        time_on: null,
        time_off: null,
        new_city: null
      }
    }
  },
  components: {},
  mounted() {
    this.init()
  },
  methods: {
    init() {
      let self = this;
      axios.get('/api/shops/', {
        params: {
          is_capital: this.isCapitalFilter,
          city: this.city
        }
      }).then(function (resp) {
        console.log(resp)
        self.shops = resp.data
        self.shops.forEach(function (e, i) {
          self.shopsX[e.id] = i;
        })
      }).catch(function (err) {
        console.log(err)
      })
    },

    toggleCapitalFilter(value) {
      this.isCapitalFilter = value
      this.init()
    },
    save() {
      let self = this;
      axios.post('/api/shops/', this.shops).then(function (resp) {
        console.log(resp.data)
        self.init()
        self.$awn.success('Мастерская сохранена')
      }).catch(function (err) {
        console.log(err.response.data)
        err.response.data.forEach(function (e) {
          console.log(e)
          self.shops[self.shopsX[e.id]].errors = e.errors
        })
      })
    },
    addShop() {
      let self = this;
      axios.put('/api/shops/', self.newShop).then(function (resp) {
        console.log(resp)
        self.newShop = {
          name: null,
          city_id: null,
          phone: null,
          time_on: null,
          time_off: null,
          new_city: null
        }
        document.querySelector(".modal-backdrop").style.display = "none"
        document.getElementById("add-shop-modal").style.display = "none"
        document.getElementById("add-shop-modal").classList.remove("show")
        self.init()
        alert('Мастерская добавлена')

      }).catch(function (err) {
        console.log(err)
      })
    }
  },
  computed: {
    realShops() {
      return this.shops.filter(function (s) {
        return s.id > 0
      })
    }
  }
}
</script>

<style>

table td, table th {
  height: 10px; /* Установка высоты ячейки */
}

select, option {
  text-align: left;
}

.input-small {
  line-height: 1.2rem;
  height: calc(1.5em + 0.15rem + 2px);
  padding: 0 0;

}

.table input, .table select {
  max-height: 22px;
  border-radius: 0;
  border: None;
  font-size: 0.8rem;
}

h4 {
  font-size: 1.5rem;
}

.list-group-item {
  border: 0;
  font-size: 0.4rem;
}

.modal-content {
  width: 55%;
}

i:hover {
  transform: scale(1.16);
}

/* Стили для активной кнопки фильтра */
.btn-outline-primary.active {
  background-color: #007bff;
  color: white;
}


</style>
