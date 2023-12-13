<template>
  <div class="container-fluid">
    <div class="row mb-5">
      <div class="col-12">
        <button class="btn btn-sm btn-secondary" @click="showUsers=!showUsers">
          <span v-text="showUsers?'Скрыть':'Показать'"></span> мастеров
        </button>
      </div>
      <div class="col-12" v-if="showUsers">
        <div class="row mb-2 mt-2">
          <button @click="checkAll(true)" class="btn btn-secondary mr-2">Выделить все</button>
          <button @click="checkAll(false)" class="btn btn-secondary">Снять выделение</button>
        </div>
        <div class="row">
          <div class="col-12 form-group mb-0 small" v-for="u in allUsers" :key="u.id">
            <input type="checkbox" class="form-check-input" :id="'user-'+u.id" v-model="u.showReport">
            <label class="form-check-label" :for="'user-'+u.id" v-text="u.username"></label>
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
          <button class="btn btn-outline-secondary" type="button"
                  @click="getReport()">Показать
          </button>
        </div>
      </div>
      <div class="col-6 text-right">
        <a class="btn btn-outline-secondary" target="_blank"
           :href="`/api/reports/workers/?report=excel&dateFrom=${dateFrom}&dateTo=${dateTo}&workers=${uids.join(',')}`">
          <i class="fa fa-download"></i>
        </a>
      </div>
    </div>
    <div class="row">
      <div class="col-12" v-if="users.length > 0">
        <table class="table-condensed table table-sm">
          <thead>
          <tr>
            <th>№</th>
            <th>ФИО</th>
            <th>Наличные</th>
            <th>Безнал</th>
            <th>Карточка</th>
            <th>Итого</th>
            <th>Зарплата</th>
            <th>Проработал дней</th>
          </tr>
          </thead>
          <tbody>
          <tr v-for="(u, idx) in users" :key="u.id">
            <td v-text="idx+1"></td>
            <td v-text="u.username"></td>
            <td v-text="u.cache"></td>
            <td v-text="u.bank"></td>
            <td v-text="u.card"></td>
            <td v-text="u.total"></td>
            <td v-text="u.salary"></td>
            <td v-text="u.days"></td>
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
const moment = require('moment');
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

const allUsers = JSON.parse(document.getElementById('allUsers').innerText)
allUsers.forEach(function (u) {
  u.showReport = true
})
export default {
  name: 'ReportWorkers',
  data() {
    return {
      user: JSON.parse(document.getElementById('userData').innerText),
      dateFrom: dateFrom,
      dateTo: dateTo,
      users: [],
      allUsers: allUsers,
      showUsers: false,
      uids: []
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
      self.uids = []
      self.allUsers.forEach(function (u) {
        if (u.showReport) {
          self.uids.push(u.id)
        }
      })
      let uid = self.uids.join(',')
      let dateFrom = moment(self.dateFrom).format('YYYY-MM-DD')
      let dateTo = moment(self.dateTo).format('YYYY-MM-DD')
      axios.get(`/api/reports/workers/?dateFrom=${dateFrom}&dateTo=${dateTo}&workers=${uid}`).then(function (resp) {
        self.users = resp.data
      }).catch(function (err) {
        console.log(err)
      })
    },
    checkAll(val) {
      this.allUsers.forEach(function (u) {
        u.showReport = val
      })
    }
  },
  computed: {}
}
</script>

<style scoped>

</style>
