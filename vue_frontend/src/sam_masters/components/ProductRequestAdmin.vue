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
       <div class="accordion col-12" id="accordionExample">
        <div class="card" v-for="(doc, idx) in documents" :key="doc.id"
             >
            <div class="card-header" data-toggle="collapse"
                 :data-target="'#collapse-'+doc.id"
                 :aria-expanded="(idx==0)?true:false"
                 :class="doc.accepted_at === null ?'':'bg-light-green'"
            >
                <h6 class="title">
                  Заявка №{{doc.id}} от {{ formatDate(doc.ts) }}
                  <span v-if="doc.accepted_at !== null ">
                    (получено {{formatDate(doc.accepted_at)}}, {{doc.accepted_by.username}})</span>
                  <span class="accicon">
                  <i class="fas fa-angle-down rotate-icon"></i>
                </span>
                </h6>
            </div>
            <div :id="'collapse-'+doc.id" class="collapse"
                 :class="(idx==0)?'show':''"
                 data-parent="#accordionExample">
                <div class="card-body">
                  <p class="text-right" >

                    <button v-if="doc.can_edit_accepted_qty"
                        class="btn btn-sm btn-info"
                    @click="acceptDocument(doc)">Приходовать</button>
                    <button class="btn btn-sm btn-warning">
                      <i class="fa-solid fa-plus"></i>
                    </button>
                    <button v-if="doc.can_edit_qty" title="Сохранить количество"
                            @click="updateQty(doc)"
                        class="btn btn-sm btn-info">Сохранить</button>
                  </p>
                    <table class="table table-sm table-condensed">
                      <thead>
                        <tr>
                          <th>№</th>
                          <th>Группа</th>
                          <th>Артикул</th>
                          <th>Запрошено</th>
                          <th
                              v-if="doc.can_edit_accepted_qty || doc.accepted_at !== null">Получено</th>
                          <th>Мастер</th>
                          <th>Примечание</th>
                          <th v-if="doc.can_edit_qty"></th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr v-for="(x, idx) in doc.items" :key="x.id">
                          <td>{{idx+1}}</td>
                          <td>{{x.item.group_name}}</td>
                          <td>{{x.item.sku}}</td>
                          <td>
                            <span v-if="!doc.can_edit_qty" v-text="x.qty"></span>
                            <div v-if="doc.can_edit_qty"
                                 class="form-group form-group-sm mb-0 w-5em">
                              <input  type="number" class="form-control form-control-sm"
                                   step="1" v-model="x.qty">
                            </div>
                            <span class="btn-group-xs float-right">
                              <button class="btn btn-secondary btn-xs" title="Подставить значение"
                                v-if="doc.can_edit_accepted_qty"
                                    @click="x.accepted_qty = x.qty"
                            >
                              <i class="fa fa-forward"></i>
                            </button>

                            </span>

                          </td>
                          <td class="" v-if="doc.can_edit_accepted_qty || doc.accepted_at !== null">
                            <div class="form-group form-group-sm w-5em mb-0" v-if="doc.can_edit_accepted_qty">
                              <input class="form-control form-control-xs"
                                   type="number" min="0" step="1" v-model="x.accepted_qty">
                            </div>
                            <span v-if="doc.accepted_at !== null" v-text="x.accepted_qty"></span>

                          </td>
                          <td>{{x.user_name}}</td>
                          <td>
                            <div class="form-group form-group-sm mb-0" v-if="doc.can_edit_qty">
                              <input type="text" v-model="x.comment" class="form-control form-control-xs">
                            </div>
                            <span v-if="!doc.can_edit_qty">{{x.comment}}</span>
                          </td>
                          <td  v-if="doc.can_edit_qty">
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
  name: 'ProductRequestAdmin',
  components: {},
  props: {
    isAccept: null
  },

  data() {
    return {
      staticRoot: '',
      categories: categories,
      documents: [],
      dateFrom: moment().subtract(1, 'M').format('YYYY-MM-DD'),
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
      let  dateFrom = moment(self.dateFrom).format('YYYY-MM-DD')
      let dateTo =  moment(self.dateTo).format('YYYY-MM-DD')
      axios.get(`/api/product-requests-list/?dateFrom=${dateFrom}&dateTo=${dateTo}`).then(function (resp) {
        resp.data.forEach(function (doc) {
          console.log(doc.can_edit_accepted_qty)
          doc.product_requests.forEach(function (r) {
            r.items.forEach(function (item) {
              if (doc.can_edit_accepted_qty && item.accepted_qty === null){

                item.accepted_qty = 0
                console.log(item)
              }
            })
          })
        })
        self.documents = resp.data
      }).catch(function (err) {
        console.log(err)
      })
    },
    updateQty(doc){
      let self = this
      let data = {request: doc.id, items: []}
        doc.product_requests.forEach(function (req) {
          req.items.forEach(function (item) {
            data.items.push({id: item.id, qty: item.qty, comment: item.comment})
        })
      })
      axios.put('/api/product-requests-list/', data).then(function (resp) {
        console.log(resp.data)
        if(resp.data.result){
          self.initData()
        }
      }).catch(function (err) {
        console.log(err);
        alert('Заполните все значения')
      })
    },

    acceptDocument(document) {
      let self = this
      let data = {request: document.id, items: []}
      document.product_requests.forEach(function (req) {
        req.items.forEach(function (item) {
          data.items.push({id: item.id, accepted_qty: item.accepted_qty})
        })
      })
      axios.post('/api/product-requests-list/', data).then(function (resp) {
        console.log(resp.data)
        if(resp.data.result){
          self.initData()
        }
      }).catch(function (err) {
        console.log(err);
        alert('Заполните все значения')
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
</style>
