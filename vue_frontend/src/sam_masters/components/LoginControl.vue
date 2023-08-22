<template>
  <div class="container-fluid">
    LoginControl
  </div>

</template>

<script>

// const products = JSON.parse(document.getElementById('AllProducts').innerText)
// const productX = {}
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
const moment = require('moment');
let cities = JSON.parse(document.getElementById('cities').innerText)
cities.forEach(function (c) {
  if(c.id!==1){
    c.active = false;
  }
})
let prevMonday = new Date();


export default {
  name: 'LoginControl',
  data() {
    return {
      date: moment(prevMonday).format('YYYY-MM-DD'),
      schedule: {},
      cities: cities,
      showRows: true,
      message: null,
      user: JSON.parse(document.getElementById('userData').innerText)
    }
  },
  mounted() {
    this.getSchedule(true)

  },
  methods: {
    getSchedule(reset) {
      let self = this;
      if (reset) {
        this.message = null;
      }
      self.showRows = false
      axios.get(self.apiURL()).then(function (resp) {
        self.schedule = resp.data
        self.showRows = true
      }).catch(function (err) {
        console.log(err);
      });
    },
    shop_options(ids) {
      let options = []
      for (let c = 0; c < ids.length; c++) {
        if (this.schedule.shop_x[ids[c]] !== undefined) {
          options.push(this.schedule.shop_x[ids[c]])
        }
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
      axios.post(self.apiURL(), postData).then(function (resp) {
        console.log(resp)
        self.message = resp.data.message
        self.schedule = resp.data
        // self.getSchedule(false);
      }).catch(function (err) {
        console.log(err)
      })
    },
    apiURL() {
      let cities = []
      this.cities.forEach(function (c) {
        if (c.active) {
          cities.push(c.id)
        }
      })
      cities = cities.join(',')
      let dateTo = moment(this.dateFrom).add(6, 'days').format('YYYY-MM-DD')
      let dateFrom = moment(this.dateFrom).format('YYYY-MM-DD')
      return `/api/work-schedule/?dateFrom=${dateFrom}&dateTo=${dateTo}&cities=${cities}`
    },

  },

  computed: {}

}
</script>

<style scoped>
.tbl-scroll {
  max-width: 100%;
  overflow-x: scroll;
}
.rest {
  color: #721c24;
}
.currentUser {
  background-color: yellow;
}
.table-sm th, .table-sm td {
    padding: 0.15rem;
  line-height: 100%;
}
</style>
