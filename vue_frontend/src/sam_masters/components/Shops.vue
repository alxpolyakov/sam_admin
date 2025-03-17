<template>
  <div class="container container-fluid">
    <div class="row mb-3">
      <div class="col-6 text-right">


      </div>
      <div class="col-6 text-right">
        <button class="btn btn-info mr-3" data-toggle="modal" data-target="#add-shop-modal">+&nbsp;Добавить</button>
        <div class="modal fade" id="add-shop-modal" tabindex="-1" role="dialog" aria-labelledby="add-shop-modal-lbl" aria-hidden="true">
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
              </div></div>


              <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-dismiss="modal">Закрыть</button>
                <button type="button" class="btn btn-primary" @click="addShop()">Добавить</button>
              </div>
            </div>
          </div>
        </div>
        <button class="btn btn-primary" @click="save()">
          <i class="fa-solid fa-floppy-disk"></i>&nbsp;Сохранить</button>
      </div>
    </div>
    <div class="row">
      <div class="col-12">
        <table class="table table-responsive table-sm">
          <thead>
          <tr>
            <th>#</th>
            <th>Мастерская</th>
            <th>Город</th>
            <th>Время открытия</th>
            <th>Время закрытия</th>
            <th>Телефон для SMS</th>
          </tr>
          </thead>
          <tbody>
          <tr v-for="shop in realShops" :key="shop.id">
            <td class="form-group">
              <input class="form-control input-sm" size="3" v-model="shop.sort">
            </td>
            <td class="form-group" >
              <input class="form-control input-sm" v-model="shop.name" style="min-width: 25rem">
            </td>

            <select class="form-control input-small input-sm" v-model="shop.city_id" style="width: 100%">
                    <option></option>
                    <option v-for="c in cities" :key="c.id" :value="c.id" v-text="c.name"></option>
            </select>

            <td class="form-group">
              <input class="form-control input-sm" type="time" v-model="shop.time_on">
            </td>
            <td class="form-group">
              <input class="form-control input-sm" type="time" v-model="shop.time_off">
            </td>
            <td class="form-group input-sm">
              <input v-model="shop.phone" type="text"
                     class="form-control input-sm" required >
              <div class="text-danger small"
                   v-if="shop.errors && shop.errors.phone !== undefined" >{{shop.errors.phone[0]}}</div>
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
    init(){
      let self = this
      axios.get('/api/shops/').then(function (resp) {
        console.log(resp)
        self.shops = resp.data
        self.shops.forEach(function (e, i) {
          self.shopsX[e.id] = i;
        })
      }).catch(function (err) {
        console.log(err)
      })
    },
    save() {
      let self = this;
      axios.post('/api/shops/',this.shops).then(function (resp) {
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
.input-sm {
  font-size: 0.8rem;
  line-height: 1.2rem;
  height: calc(1.5em + 0.35rem + 2px);
  padding: 0.275rem 0.75rem;
}
.table-sm td.form-group {
  padding-bottom: 0;
}
.input-sm {
  font-size: 0.8rem;
  line-height: 1.2rem;
  height: calc(1.5em + 0.35rem + 2px);
  padding: 0.275rem 0.75rem;
}
.table-sm input {
  color: #212529;
}
</style>
