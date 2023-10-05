<template>
  <div class="container-fluid">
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
      <div class="col-12" v-if="users.length > 0">
        <table class="table-condensed table table-sm">
          <thead>
            <tr>
              <th>№</th>
              <th>Предприятие</th>
              <th>ФИО</th>
              <th>Должность</th>
              <th v-for="(d, i) in days" :key="i" v-text="d"></th>
              <th>Итого часов</th>
              <th>Итого дней</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(u, idx) in users" :key="u.id">
              <td v-text="idx+1"></td>
              <td v-text="u.firm_name"></td>
              <td v-text="u.username"></td>
              <td v-text="u.duty"></td>
              <td v-for="(d, j) in u.data" :key="j">
                <span v-if="d.duration === 0" >В</span>
                <span v-else v-text="Math.round(d.duration/3600)"></span>
              </td>
              <td v-text="u.total_hours"></td>
              <td v-text="u.total_days"></td>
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
// const allShops = JSON.parse(document.getElementById('all-shops').innerText)
let df = new Date()
df.setDate(1);
let dateFrom = `${df.getFullYear()}-${(df.getMonth()+'').padStart(2, '0')}-${(''+df.getDate()).padStart(2, '0')}`
df = new Date()
df.setDate(1);
df.setHours(-1)

let today = new Date();
let endOfLastMonth = new Date(today.getFullYear(),today.getMonth(),0)
df = endOfLastMonth
console.log(df)
let dateTo = `${df.getFullYear()}-${(df.getMonth()+1+'').padStart(2, '0')}-${(''+df.getDate()).padStart(2, '0')}`
console.log(dateTo)

export default {
  name: 'ReportCard',
  data() {
    return {
      user: JSON.parse(document.getElementById('userData').innerText),
      dateFrom: dateFrom,
      dateTo: dateTo,
      days: [],
      users: []
    }
  },
  components: {},
  mounted() {
    this.getReport()

  },
  methods: {
    getReport() {
      let self = this
      if(self.dateFrom === null || self.dateTo === null){
        return
      }
      axios.get(`/api/report-cards/?dateFrom=${self.dateFrom}&dateTo=${self.dateTo}`).then(function (resp) {
        self.days = resp.data.days
        self.users = resp.data.users
      })
    }
  },
  computed: {
  }
}
</script>

<style scoped>

</style>
