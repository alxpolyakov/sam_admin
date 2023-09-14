<template>
  <div class="container container-fluid">
    <div class="row mb-3">
      <div class="col-12 text-right">
        <button class="btn btn-primary" @click="save()">
          <i class="fa-solid fa-floppy-disk"></i>&nbsp;Сохранить</button>
      </div>
    </div>
    <div class="row">
      <div class="col-12">
        <table class="table table-responsive">
          <thead>
          <tr>
            <th>#</th>
            <th>Мастерская</th>
            <th>Время открытия</th>
            <th>Время закрытия</th>
            <th>Телефон для SMS</th>
          </tr>
          </thead>
          <tbody>
          <tr v-for="shop in realShops" :key="shop.id">
            <td v-text="String(shop.sort).padStart(2, '0')"></td>
            <td v-text="shop.name"></td>
            <td class="form-group">
              <input class="form-control" type="time" v-model="shop.time_on">
            </td>
            <td class="form-group">
              <input class="form-control" type="time" v-model="shop.time_off">
            </td>
            <td class="form-group">
              <input v-model="shop.phone" type="text"
                     class="form-control" required >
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
      shopsX: {}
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
      axios.post('/api/shops/', self.shops).then(function (resp) {
        console.log(resp.data)
      }).catch(function (err) {
        console.log(err.response.data)
        err.response.data.forEach(function (e) {
          console.log(e)
          self.shops[self.shopsX[e.id]].errors = e.errors
        })
      })
    },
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

<style scoped>

</style>
