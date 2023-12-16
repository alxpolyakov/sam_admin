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
          <div class="col-12 form-group small mb-0" v-for="u in allShops" :key="u.id">
            <input type="checkbox" class="form-check-input" :id="'shop-'+u.id"
                   v-model="u.showReport">
            <label class="form-check-label" :for="'shop-'+u.id" v-text="getShopLabel(u)"></label>
          </div>
        </div>
      </div>
    </div>
    <div class="row mb-2">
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
      <div class="col-6 text-right">
        <a class="btn btn-outline-secondary" target="_blank"
           :href="`/api/reports/shops/?report=excel&dateFrom=${dateFrom}&dateTo=${dateTo}&shops=${sid.join(',')}`">
          <i class="fa fa-download"></i>
        </a>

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
          <th v-text="i+1"></th>
          <td v-text="getShopLabel(s)"></td>
          <td v-text="formatNumber(s.total)"></td>
          <td v-text="formatNumber(s.cache)"></td>
          <td v-text="formatNumber(s.bank)"></td>
          <td v-text="formatNumber(s.card)"></td>
          <td v-text="formatNumber(s.services)"></td>
          <td v-text="formatNumber(s.goods)"></td>
        </tr>
        </tbody>
        <tfoot>
        <tr>
          <th colspan="2">Итого</th>
          <th v-text="formatNumber(totals.total)"></th>
          <th v-text="formatNumber(totals.cache)"></th>
          <th v-text="formatNumber(totals.bank)"></th>
          <th v-text="formatNumber(totals.card)"></th>
          <th v-text="formatNumber(totals.services)"></th>
          <th v-text="formatNumber(totals.goods)"></th>
        </tr>
        </tfoot>
      </table>
    </div>
    <div class="rot mt-2 mb-2">
      <div class="col-12">
        <button class="btn btn-secondary mr-2" @click="expandAll(true)">Развернуть все</button>
        <button class="btn btn-secondary mr-2" @click="expandAll(false)">Свернуть все</button>
      </div>
    </div>
    <div class="row">
      <div class="accordion col-12" id="accordionExample">
        <div class="card" v-for="s in sid" :key="s"
        >
          <div class="card-header" data-toggle="collapse"
               :data-target="'#collapse-'+ s"
               :aria-expanded="allShopsX[s].showDetails"
               @click="checkShopReady(s)"
          >
            <h6 class="title">
              {{ getShopLabel(allShopsX[s]) }}
              <span class="accicon">
                  <i class="fas fa-angle-down rotate-icon"></i>
              </span>
            </h6>
          </div>
          <div :id="'collapse-'+s" class="collapse" :class="allShopsX[s].showDetails?'show':''">
            <div class="card-body">
              <p class="mb-0">Отчет о выполненной работе с {{ formatDate(dateFrom) }} по {{ formatDate(dateTo) }}.
                Мастерская: {{ allShopsX[s].name }}</p>

              <table class="table-condensed table table-sm width-auto" v-if="shopsX[s] !== undefined">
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
                <tr v-for="(r, j) in shopsX[s].data" :key="j">
                  <td v-text="formatDate(r.date)"></td>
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
                <tfoot>
                <tr>
                  <th>Итого:</th>
                  <td>{{ formatNumber(shopsX[s].total.total) }}</td>
                  <td>{{ formatNumber(shopsX[s].total.cache) }}</td>
                  <td>{{ formatNumber(shopsX[s].total.bank) }}</td>
                  <td>{{ formatNumber(shopsX[s].total.card) }}</td>
                  <td>{{ formatNumber(shopsX[s].total.services) }}</td>
                  <td>{{ formatNumber(shopsX[s].total.goods) }}</td>
                  <td></td>
                  <td>{{ formatNumber(shopsX[s].total.salary) }}</td>
                </tr>
                </tfoot>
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

let dateFrom = `${df.getFullYear()}-${(df.getMonth() + 1 + '').padStart(2, '0')}-${('' + df.getDate()).padStart(2, '0')}`
df = new Date()
df.setDate(1);
df.setHours(-1)

let today = new Date();


let dateTo = `${today.getFullYear()}-${(today.getMonth() + 1 + '').padStart(2, '0')}-${('' + today.getDate()).padStart(2, '0')}`
// console.log(dateTo)
const allShops = []
let allShopsX = {}
JSON.parse(document.getElementById('all-shops').innerText).forEach(function (s) {
  s.showReport = true
  s.showDetails = false;
  if (!s.show_report) {
    return
  }
  allShopsX[s.id] = s
  allShops.push(s)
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
      totals: {
        total: 0,
        cache: 0,
        bank: 0,
        card: 0,
        goods: 0,
        services: 0
      }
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
        let keys = ['total', 'cache', 'bank', 'card', 'goods', 'services']
        keys.forEach(function (k) {
          self.totals[k] = 0
        })
        resp.data.forEach(function (el) {
          keys.forEach(function (k) {
            self.totals[k] += parseFloat(el[k])
          })
        })
      }).catch(function (err) {
        console.log(err)
      })
      self.sid.forEach(function (s) {
        self.getShopReport(s)
      })
    },
    getShopReport(shopId) {
      let self = this
      let dateFrom = moment(self.dateFrom).format('YYYY-MM-DD')
      let dateTo = moment(self.dateTo).format('YYYY-MM-DD')
      let url = `/api/reports/shop/${shopId}/?dateFrom=${dateFrom}&dateTo=${dateTo}`
      axios.get(url).then(function (resp) {
        self.shopsX[shopId] = resp.data
        // self.shopsX = JSON.parse(JSON.stringify(self.shopsX))
      }).catch(function (err) {
        console.log(err)
      })
    },
    checkShopReady(s) {
      console.log(this.shopsX[s])
      if (!this.shopsX[s]) {
        this.getShopReport(s)
      }
    },
    getShopLabel(shop) {
      return `${String(shop.sort)}-${shop.name}`
    },
    formatNumber(n) {
      if (n === null) {
        return '0.00'
      }
      return (Math.round(n * 100) / 100).toFixed(2)
    },
    checkAll() {
      this.allShops.forEach(function (s) {
        s.showReport = true
      })
    },
    unCheckAll() {
      this.allShops.forEach(function (s) {
        s.showReport = false
      })
    },
    formatDate(value) {
      return moment(value).format('DD.MM.YYYY')
    },
    expandAll(val) {
      let self = this
      Object.keys(self.allShopsX).forEach(function (k) {
        self.allShopsX[k].showDetails = val
      })
    },
  },
  computed: {
    activeShopsID() {
      let ret = [];
      this.allShops.forEach(function (s) {
        if (s.showReport) {
          ret.push(s.id)
        }
      })
      return ret;
    }
  }
}
</script>

<style scoped>
.width-auto {
  width: auto !important;
}

#accordionExample .card-header {
  padding: 0.4rem 0.2rem;
}

#accordionExample .card-header h6 {
  margin-bottom: 0;
}
</style>
