<template>
  <div class="container-fluid">
    <div class="row" v-if="!newOnly">
      <div class="col-4 input-group">
        <div class="input-group-prepend">
          <span id="" class="input-group-text">Диапазон дат</span>
        </div>
        <input type="date" class="form-control" v-model="dateFrom">
        <input type="date" class="form-control" v-model="dateTo">
        <div class="input-group-append">
          <button class=" btn btn-primary" @click="initData()">Показать</button>
        </div>
      </div>
    </div>
    <div class="row">
StorageRefillReport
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

let date = new Date();
let dateFrom = new Date(date.getFullYear(), date.getMonth(), 1);


export default {
  name: 'StorageRefillReport',
  components: {},
  props: {
    newOnly: null,
    toStorage: null
  },

  data() {
    return {
      staticRoot: '',
      categories: categories,
      documents: [],
      dateFrom: moment(dateFrom).subtract('1d').format('YYYY-MM-DD'),
      dateTo:  moment().format('YYYY-MM-DD'),
      sourceURL: null,
    }
  },
  mounted() {
    this.initData()
    // let dateFrom = moment(self.dateFrom).format('YYYY-MM-DD');
    // let dateTo = moment(self.dateTo).format('YYYY-MM-DD');
    // let self = this;
    // self.dateFrom = dateFrom
    // self.dateTo = dateTo
    // self.sourceURL = `/api/product-requests-list/?dateFrom=${self.dateFrom}&dateTo=${self.dateTo}`

  },
  methods: {
    initData(){
      // let self = this;
      // let url
      // self.dateFrom = new Date().getDate()
      // let  dateFrom = moment(self.dateFrom).format('YYYY-MM-DD')
      // let dateTo =  moment(self.dateTo).format('YYYY-MM-DD')

    },
    sendToSupplier(doc){
      let self = this
      axios.post('/api/storage-admin/unprocessed/', doc).then(function () {
        self.initData()
        alert('Заявка отправлена')
      }).catch(function (err) {
        alert('Ошибка при отправке заявки')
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

<style>
.width-auto {
  width: auto !important;
}
</style>
