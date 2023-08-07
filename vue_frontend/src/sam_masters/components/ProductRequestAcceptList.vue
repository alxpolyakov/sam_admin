<template>
  <div class="container">
ProductRequestAcceptList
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
