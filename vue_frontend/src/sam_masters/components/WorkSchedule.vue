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
      <button class="btn-sm btn btn-secondary" @click="getReport()">
        Обновить
      </button>
    </div>
  </div>
  <div class="row">
    <div class="col-12 tbl-scroll">
      <table class="table table-striped" v-if="Object.keys(schedule).length">
        <thead>
          <tr>
            <th></th>
            <th v-for="(x, idx) in schedule.schedule" :key="idx" v-text="x.date"></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="x in schedule.shops" :key="x.id">
            <td v-text="x.name"></td>
            <td v-for=""></td>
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
        dateTo: moment().add(7, 'days').format('YYYY-MM-DD'),
        schedule: {}

      }
    },
    mounted() {
      this.getSchedule()

    },
    methods: {
      getSchedule(){
        let self = this;
        axios.get(`/api/work-schedule/?date?dateFrom=${self.dateFrom}&dateTo=${self.dateTo}`).then(function (resp){
          self.schedule = resp.data
        }).catch(function (err){
          console.log(err);
        });
      }

    },
    computed : {

    }

  }
</script>

<style scoped>
.tbl-scroll {
  max-width: 100%;
  overflow-x: scroll;
}

</style>
