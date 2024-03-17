<template>
  <div class="container-fluid">
    <div class="row mb-2">
      <div class="input-group col-6">
        <div class="input-group-prepend">
          <span class="input-group-text" id="">Диапазон дат</span>
        </div>
        <input type="date" class="form-control" v-model="dateFrom">
        <input type="date" class="form-control" v-model="dateTo">
        <div class="input-group-append">
          <a class="btn btn-outline-secondary" target="_blank"
             :href="`/api/reports/products-balance/?dateFrom=${dateFrom}&dateTo=${dateTo}&shops=${sid.join(',')}`">
            <i class="fa fa-download"></i>
          </a>
        </div>
      </div>
      <div class="col-6 text-right">

      </div>
    </div>
    <div class="row mb-5">
      <div class="col-12">
        <div class="row mb-2">
          <div class="col-12">
            <button @click="checkAll()" class="btn btn-secondary mr-2">Выделить все</button>
            <button @click="unCheckAll()" class="btn btn-secondary">Снять выделение</button>
          </div>
        </div>
        <div class="row">
          <div class="col-sm" v-for='(g, groupIndex) in groupedIs' v-bind:key="groupIndex">
            <div v-for='(u, index) in g' v-bind:key="index">
                <input type="checkbox" class="form-check-input" :id="'shop-'+u.id"
                   v-model="u.showReport">
                <label class="form-check-label" :for="'shop-'+u.id" v-text="getShopLabel(u)"></label>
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
console.log(dateTo)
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
  name: 'ReportProductsBalance',
  data() {
    return {
      user: JSON.parse(document.getElementById('userData').innerText),
      dateFrom: dateFrom,
      dateTo: dateTo,
      showShops: false,
      allShops: allShops,
      allShopsX: allShopsX,
      shops: [],
      shopsX: {},
      nColumns: 3,
      groupedItems: [],
    }
  },
  components: {},
  mounted() {
    this.chunk(this.allShops, Math.ceil(this.allShops.length/this.nColumns));
  },
  methods: {
    getReport() {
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
    chunk(arr, size) {
      var newArr = [];
      for (var i=0; i<arr.length; i+=size) {
        newArr.push(arr.slice(i, i+size));
      }
      this.groupedItems  = newArr;
    }
  },
  computed: {
    sid(){
      let res =[]
      this.allShops.forEach(function (s) {
        if(s.showReport){
          res.push(s.id)
        }
      })
      return res
    },
    groupedIs() {
        let arr = this.allShops;
        let size = Math.ceil(this.allShops.length / 3);
        var newArr = [];
        for (var i = 0; i < arr.length; i += size) {
            newArr.push(arr.slice(i, i + size));
        }
        return newArr;
    },
  }
}
</script>

<style scoped>
.width-auto {
  width: auto !important;
}
</style>
