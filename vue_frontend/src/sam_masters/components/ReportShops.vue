<template>
  <div class="container-fluid">
    <div class="row mb-5">
      <div class="col-12 mb-3">
        <button class="btn btn-sm btn-secondary" @click="showShops=!showShops">
          <span v-text="showShops?'Скрыть':'Показать'"></span> мастерские
        </button>
      </div>
      <div class="col-12" v-if="showShops">
        <div class="row">
          <div class="col-12">
            <button @click="checkAll()" class="btn btn-secondary mr-2">Выделить все</button>
            <button @click="unCheckAll()" class="btn btn-secondary">Снять выделение</button>
          </div>
        </div>
        <div class="row">
          <div class="col-12 form-group small" v-for="u in allShops" :key="u.id">
            <input type="checkbox" class="form-check-input" :id="'user-'+u.id"
                   v-model="u.showReport">
            <label class="form-check-label" :for="'user-'+u.id" v-text="getShopLabel(u)"></label>
          </div>
        </div>
      </div>
    </div>
    <div class="row">
      <div class="input-group col-6">
        <div class="input-group-prepend">
          <span class="input-group-text" id="">Диапазон дат</span>
        </div>
        <input type="date" class="form-control" v-model="dateFrom">
        <input type="date" class="form-control" v-model="dateTo">
        <div class="input-group-append">
          <button class="btn btn-outline-secondary" type="button" @click="getReport()">Показать</button>
        </div>
      </div>
    </div>
    <div class="row">
      <table class="table-condensed table table-sm" v-if="shops.length > 0">
        <thead>
        <tr>
          <th>№</th>
          <th>Мастерская</th>
          <th>Итого</th>
          <th>Наличные</th>
          <th>Безнал</th>
          <th>Карточка</th>
          <th>Услуги</th>
          <th>Продажа</th>
        </tr>
        </thead>
        <tbody>
        <tr v-for="(s, i) in shops" :key="s.id">
          <th v-text="i"></th>
          <td v-text="getShopLabel(s)"></td>
          <td v-text="formatNumber(s.total)"></td>
          <td v-text="formatNumber(s.cache)"></td>
          <td v-text="formatNumber(s.bank)"></td>
          <td v-text="formatNumber(s.card)"></td>
          <td v-text="formatNumber(s.services)"></td>
          <td v-text="formatNumber(s.goods)"></td>
        </tr>
        </tbody>
      </table>
    </div>
    <div class="row">
      <div class="accordion col-12" id="accordionExample">
        <div class="card" v-for="s in sid" :key="s"
        >
          <div class="card-header" data-toggle="collapse"
               :data-target="'#collapse-'+ s"
               :aria-expanded="false" >
            <h6 class="title">
              {{ allShopsX[s].name }}
              <span class="accicon">
                  <i class="fas fa-angle-down rotate-icon"></i>
              </span>
            </h6>
          </div>
          <div :id="'collapse-'+s" class="collapse" >
            <div class="card-body">
              <table class="table-condensed table table-sm width-auto"  v-if="shopsX[s] !== undefined">
                <thead>
                <tr>
                  <th>Дата</th>
                  <th>Итого</th>
                  <th>Наличные</th>
                  <th>Безнал</th>
                  <th>Карточка</th>
                  <th>Услуги</th>
                  <th>Продажа</th>
                  <th>Мастер</th>
                  <th>Доход мастера</th>
                </tr>
                </thead>
                <tbody>
                  <tr v-for="(r, j) in shopsX[s]" :key="j">
                    <td v-text="r.date"></td>
                    <td v-text="formatNumber(r.total)"></td>
                    <td v-text="formatNumber(r.cache)"></td>
                    <td v-text="formatNumber(r.bank)"></td>
                    <td v-text="formatNumber(r.card)"></td>
                    <td v-text="formatNumber(r.services)"></td>
                    <td v-text="formatNumber(r.goods)"></td>
                    <td v-text="r.master"></td>
                    <td v-text="formatNumber(r.salary)"></td>
                  </tr>
                </tbody>
              </table>
              <div v-else class="text-center">Пожалуйста подождите</div>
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
import moment from "moment/moment";

const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
// const currentShop = JSON.parse(document.getElementById('current-shop').innerText)
// const allShops = JSON.parse(document.getElementById('all-shops').innerText)
let df = new Date()
df.setDate(1);
let dateFrom = `${df.getFullYear()}-${(df.getMonth() + '').padStart(2, '0')}-${('' + df.getDate()).padStart(2, '0')}`
df = new Date()
df.setDate(1);
df.setHours(-1)

let today = new Date();
let endOfLastMonth = new Date(today.getFullYear(), today.getMonth(), 0)
df = endOfLastMonth
console.log(df)
let dateTo = `${df.getFullYear()}-${(df.getMonth() + 1 + '').padStart(2, '0')}-${('' + df.getDate()).padStart(2, '0')}`
console.log(dateTo)
const allShops = []
JSON.parse(document.getElementById('all-shops').innerText).forEach(function (s) {
  if(!s.show_report){
    return
  }

  allShops.push(s)
})
let allShopsX = {}
allShops.forEach(function (s) {
  if(!s.show_report){
    return
  }
  s.showReport = true
  allShopsX[s.id] = s
})

export default {
  name: 'ReportShops',
  data() {
    return {
      user: JSON.parse(document.getElementById('userData').innerText),
      dateFrom: dateFrom,
      dateTo: dateTo,
      days: [],
      users: [],
      showShops: false,
      allShops: allShops,
      allShopsX: allShopsX,
      shops: [],
      sid: [],
      shopsX: {},
    }
  },
  components: {},
  mounted() {
    this.getReport()

  },
  methods: {
    getReport() {
      let self = this
      if (self.dateFrom === null || self.dateTo === null) {
        return
      }
      let dateFrom = moment(self.dateFrom).format('YYYY-MM-DD')
      let dateTo = moment(self.dateTo).format('YYYY-MM-DD')
      let sid = []
      self.sid = []
      self.allShops.forEach(function (s) {
        if (s.showReport) {
          sid.push(s.id)
          self.sid.push(s.id)
        }
      })

      sid = sid.join(',')
      axios.get(`/api/reports/shops/?dateFrom=${dateFrom}&dateTo=${dateTo}&shops=${sid}`).then(function (resp) {
        self.shops = resp.data
      }).catch(function (err) {
        console.log(err)
      })
      self.sid.forEach(function (s) {
        let url = `/api/reports/shop/${s}/?dateFrom=${dateFrom}&dateTo=${dateTo}`
        axios.get(url).then(function (resp) {
          self.shopsX[s] = resp.data
          JSON.parse(JSON.stringify(self.shopsX))
        }).catch(function (err) {
          console.log(err)
        })
      })

    },
    getShopLabel(shop) {
      return `${String(shop.sort).padStart(2, '0')}-${shop.name}`
    },
    formatNumber(n) {
      if (n === null) {
        return '0.00'
      }
      return (Math.round(n * 100) / 100).toFixed(2)
    },
    checkAll(){
      this.allShops.forEach(function (s) {
        s.showReport = true
      })
    },
    unCheckAll(){
      this.allShops.forEach(function (s) {
        s.showReport = false
      })
    }



  },
  computed: {}
}
</script>

<style scoped>
.width-auto {
  width: auto !important;
}
</style>
