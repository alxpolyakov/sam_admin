<template>
  <div class="container">
    <div v-if="productRequests.length>0" class="row">
      <div class="card mb-3" v-for="z in productRequests" :key="z.id">
        <div class="card-body" :class="z.is_received?'':'bg-light-green'">
          <h4>Заявка №{{z.id}} от {{formatDate(z.ts)}} {{z}}
            <span v-if="z.is_received">(получено)</span>
          </h4>
          <div class="text-right" v-if="!z.is_received">
            <button class="btn btn-sm btn-primary" @click="acceptRequest(z)">Приходовать</button>
          </div>
        <table class="table table-condensed table-responsive table-sm">
          <thead>
            <tr>
              <th>№</th>
              <th>Группа</th>
              <th>Наименование</th>
              <th>Количество</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(x, idx) in z.items" :key="idx">
              <td v-text="idx+1"></td>
              <td>{{x.item.group_name}}</td>
              <td v-text="x.item.sku"></td>
              <td v-text="x.qty"></td>
            </tr>
          </tbody>
        </table>
       </div>
      </div>

    </div>
    <div v-if="productRequests.length === 0" class="row">
      Нет выполненных заявок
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
  name: 'ProductsRequestList',
  components: {},
  data() {
    return {
      staticRoot: '',
      categories: categories,
      productRequests: [],
    }
  },
  mounted() {
    this.initData()
  },
  methods: {
    initData(){
      let self = this;
      axios.get('/api/product-requests-list/').then(function (resp) {
        self.productRequests = resp.data
      }).catch(function (err) {
        console.log(err)
      })
    },
    acceptRequest(item) {
      let self = this
      axios.post('/api/product-requests-list/', {request: item.id}).then(function (resp) {
        console.log(resp.data)
        if(resp.data.result){
          self.initData()
        }
      }).catch(function (err) {
        console.log(err);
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
