<template>
<div class="container">
  <div class="row">
    <div class="col-2 form-group">
      <input type="date" class="form-control" v-model="dateFrom">
    </div>
    <div class="col-2 form-group">
      <input type="date" class="form-control" v-model="dateTo">
    </div>
    <div class="col-2">
      <button class="btn-sm btn btn-secondary" @click="getSchedule()">
        Обновить
      </button>
    </div>
    <div class="col-2">
      <button class="btn-sm btn btn-secondary" @click="save()">Сохранить</button>
    </div>
  </div>
  <div class="row">
    <div class="col-12 tbl-scroll">
      <table class="table table-striped table-condensed table-sm" v-if="Object.keys(schedule).length">
        <thead>
          <tr>
            <th></th>
            <th v-for="(x, idx) in schedule.schedule" :key="idx" v-text="x.date"></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(x, num) in schedule.users" :key="x.id">
            <td class="small" v-text="num+1"></td>
            <td class="small" v-text="x.username"></td>
            <td v-for="(r, _i) in x.assign" :key="_i">
              <div class="form-group">
                <select v-model="r.shop_id" class="form-control form-control-sm">
                  <option :value="null">Не назначено</option>
                  <option v-for="(s, _j) in shop_options(x.shops)" :key="_j"
                          :value="s.id" v-text="s.name"></option>
                  <option :value="-1">Выходной</option>
                  <option :value="-2">Отпуск</option>
                </select>
              </div>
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
const moment = require('moment');


  export default {
    name: 'WorkSchedule',
    data () {
      return {
        dateFrom: moment().format('YYYY-MM-DD'),
        dateTo: moment().add(6, 'days').format('YYYY-MM-DD'),
        schedule: {}

      }
    },
    mounted() {
      this.getSchedule()

    },
    methods: {
      getSchedule(){
        let self = this;
        axios.get(`/api/work-schedule/?date?dateFrom=${this.dateFrom}&dateTo=${this.dateTo}`).then(function (resp){
          self.schedule = resp.data
        }).catch(function (err){
          console.log(err);
        });
      },
      shop_options(ids){
        let options = []
        for (let c=0; c< ids.length; c++) {
          options.push(this.schedule.shop_x[ids[c]])
        }
        return options
      },
      save() {
        let postData = []
        let self = this
        self.schedule.users.forEach(function (user) {
          user.assign.forEach(function (assign) {
            postData.push(assign)
          })
        })
        axios.post(`/api/work-schedule/?date?dateFrom=${this.dateFrom}&dateTo=${this.dateTo}`).then(function (resp) {
          console.log(resp)
        }).catch(function (err) {
          console.log(err)
        })
      }

    },
    computed : {
      apiURL(){
        return `/api/work-schedule/?date?dateFrom=${this.dateFrom}&dateTo=${this.dateTo}`
      }

    }

  }
</script>

<style scoped>
.tbl-scroll {
  max-width: 100%;
  overflow-x: scroll;
}

</style>
