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
        <button class="btn-sm btn btn-primary" @click="initData()">Показать</button>
      </div>
    </div>
    <div class="row" v-if="productRequests.length > 0">
      <div class="accordion" id="accordionExample">
        <div class="card" v-for="(req, idx) in productRequests" :key="idx">
            <div class="card-header" data-toggle="collapse"
                 :data-target="'#collapse-'+idx"
                 :aria-expanded="(idx==0)?true:false">
                <h4 class="title"> {{ formatDate(req.ts) }}
                  <span class="accicon">
                  <i class="fas fa-angle-down rotate-icon"></i>
                </span>
                </h4>

            </div>
            <div :id="'collapse-'+idx" class="collapse"
                 :class="(idx==0)?'show':''"
                 data-parent="#accordionExample">
                <div class="card-body">
                    <table class="table table-sm table-condensed">
                      <thead>
                        <tr>
                          <th>№</th>
                          <th>Группа</th>
                          <th>Артикул</th>
                          <th>Количество</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr v-for="(x, i) in req.items" :key="x.id">
                          <td>{{i+1}}</td>
                          <td>{{x.product.group_name}}</td>
                          <td>{{x.product.sku}}</td>
                          <td>{{x.qty}}</td>
                        </tr>
                      </tbody>
                    </table>
                </div>
            </div>
        </div>
       </div>

    </div>
  </div>
</template>

<script>
const moment = require('moment');

const categories = JSON.parse(document.getElementById('key-types').innerText)
// const products = JSON.parse(document.getElementById('AllProducts').innerText)
// const productX = {}
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';

export default {
  name: 'ProductRequestAcceptList',
  components: {},
  data() {
    return {
      staticRoot: '',
      categories: categories,
      productRequests: [],
      dateFrom: moment().add(-7, 'days').format('YYYY-MM-DD'),
      dateTo:  moment().format('YYYY-MM-DD'),
    }
  },
  mounted() {
    this.initData()
  },
  methods: {
    initData(){
      let self = this;
      axios.get(`/api/product-accept-list/?dateFrom=${self.dateFrom}&dateTo=${self.dateTo}`).then(function (resp) {
        self.productRequests = resp.data
      }).catch(function (err) {
        console.log(err)
      })
    },
    formatDate(value) {
      return moment(value).format('DD.MM.YYYY kk:mm:ss')
    },
  },
  computed: {
  },

}
</script>

<style scoped>
.bg-light-green {
  background-color: #8fd19e;
}
</style>
