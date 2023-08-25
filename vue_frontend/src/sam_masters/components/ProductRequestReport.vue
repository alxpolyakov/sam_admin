<template>
  <div class="container-fluid">
    <div class="row">
      <div class="col-2 form-group">
        <input type="date" class="form-control" v-model="dateFrom">
      </div>
      <div class="col-2 form-group">
        <input type="date" class="form-control" v-model="dateTo">
      </div>
      <div class="col-2">
        <button class=" btn btn-primary" @click="initData()">Показать</button>
      </div>
    </div>
    <div class="row">
       <div class="accordion" id="accordionExample">
        <div class="card" v-for="(req, idx) in productRequests" :key="req.id"
             >
            <div class="card-header" data-toggle="collapse"
                 :data-target="'#collapse-'+req.id"
                 :aria-expanded="(idx==0)?true:false"
                 :class="req.is_received?'':'bg-light-green'"
            >
                <h4 class="title">
                  Заявка №{{req.id}} от {{ formatDate(req.ts) }}
                  <span v-if="req.is_received">(получено)</span>
                  <span class="accicon">
                  <i class="fas fa-angle-down rotate-icon"></i>
                </span>
                </h4>
            </div>
            <div :id="'collapse-'+req.id" class="collapse"
                 :class="(idx==0)?'show':''"
                 data-parent="#accordionExample">
                <div class="card-body">
                  <p v-if="!req.is_received">
                    <button class="btn btn-sm btn-outline-secondary"
                    @click="acceptRequest(req)">Приходовать</button>
                  </p>
                    <table class="table table-sm table-condensed">
                      <thead>
                        <tr>
                          <th>№</th>
                          <th>Группа</th>
                          <th>Артикул</th>
                          <th>Количество</th>
                          <th>Мастер</th>
                          <th>Примечание</th>
                          <th v-if="!req.is_received"></th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr v-for="(x, i) in req.items" :key="x.id">
                          <td>{{i+1}}</td>
                          <td>{{x.item.group_name}}</td>
                          <td>{{x.item.sku}}</td>
                          <td>{{x.qty}}</td>
                          <td>{{x.user_name}}</td>
                          <td>{{x.comment}}</td>
                          <td v-if="!req.is_received">
                            <button class="btn btn-danger btn-sm">
                              <i class="fa-solid fa-trash" @click="delItem(x.id)"></i>
                            </button>
                          </td>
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
  name: 'ProductRequestReport',
  components: {},
  props: {
    isAccept: null
  },

  data() {
    return {
      staticRoot: '',
      categories: categories,
      productRequests: [],
      dateFrom: moment().add(-28, 'days').format('YYYY-MM-DD'),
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
      let self = this;

      // self.dateFrom = new Date().getDate()

      axios.get(`/api/product-requests-list/?dateFrom=${self.dateFrom}&dateTo=${self.dateTo}`).then(function (resp) {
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
    delItem(id){
      let self = this
      axios.delete(`/api/product-requests-list/${id}/`, ).then(function (resp) {
        console.log(resp.data)
        self.initData()
      }).catch(function (err) {
        console.log(err)
      })

    }
  },
  computed: {
  },

}
</script>

<style scoped>
.bg-light-green {
  background-color: #8fd19e;
}
.btn-sm {
  padding: 0 0.2rem !important;
}

</style>
