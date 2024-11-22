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
      <div class="col-1">
        <a class="btn btn-secondary" title="Скачать отчет в Excel" :href="`/api/storage-admin/processed/?dateFrom=${dateFrom}&dateTo=${dateTo}&excel=true`">
          <i class="fa fa-download" ></i>
        </a>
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
                  Заявка №{{doc.id}} от {{ formatDate(doc.ts) }}&nbsp;Мастерская №{{doc.shop.sort}} {{doc.shop.name}}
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
                  <p class="" >
                    <button v-if="newOnly"
                            @click="sendToShop(doc)" class="btn btn-sm btn-info">Отгрузить</button>
                  </p>
                    <table class="table table-sm table-condensed width-auto">
                      <thead>
                        <tr>
                          <th>№</th>
                          <th>Группа</th>
                          <th>Артикул</th>
                          <th>Количество</th>
                          <th>Мастер</th>
                          <th>Телефон</th>
                          <th>Примечание</th>
                          <th></th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr v-for="(x, idx) in doc.items" :key="x.id">
                          <td>{{idx+1}}</td>
                          <td>{{x.item.group_name}}</td>
                          <td>{{x.item.sku}}</td>
                          <td>
                            <span v-if="!newOnly" v-text="x.qty"></span>
                            <div v-if="newOnly"
                                 class="form-group form-group-sm mb-0 w-5em">
                              <input  type="number" class="form-control form-control-sm"
                                   step="1" v-model="x.qty">
                            </div>
                            <span class="btn-group-xs float-right">
                              <button class="btn btn-secondary btn-xs" title="Подставить значение"
                                v-if="!newOnly"
                                    @click="x.accepted_qty = x.qty"
                            >
                              <i class="fa fa-forward"></i>
                            </button>

                            </span>

                          </td>
                          <td class="" v-if="!newOnly">
                            <div class="form-group form-group-sm w-5em mb-0" v-if="doc.can_edit_accepted_qty">
                              <input class="form-control form-control-xs"
                                   type="number" min="0" step="1" v-model="x.accepted_qty">
                            </div>
                            <span v-if="doc.accepted_at !== null" v-text="x.accepted_qty"></span>

                          </td>
                          <td>{{x.user_name}}</td>
                          <td>{{x.user.phone}}</td>
                          <td>
                            <div class="form-group form-group-sm mb-0" v-if="doc">
                              <input type="text" v-model="x.comment" class="form-control form-control-xs">
                            </div>
                          </td>
                          <td><button title="Сохранить количество"
                            @click="updateQty(doc)"
                        class="btn btn-sm btn-info"><i class="far fa-save"></i></button></td>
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
  name: 'StorageAdmin',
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
      let url
      // self.dateFrom = new Date().getDate()
      let  dateFrom = moment(self.dateFrom).format('YYYY-MM-DD')
      let dateTo =  moment(self.dateTo).format('YYYY-MM-DD')
      if (self.newOnly) {
        if(!self.toStorage){
          url = '/api/storage-admin/unprocessed/'
        }
      } else {
        if(!self.toStorage){
          url = `/api/storage-admin/processed/?dateFrom=${dateFrom}&dateTo=${dateTo}`
        }
      }
      axios.get(url).then(function (resp) {
        resp.data.forEach(function (doc) {
          doc.product_requests.forEach(function (r) {
            r.items.forEach(function (item) {
              item.accepted_qty = 0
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
    sendToShop(doc){
      let self = this
      axios.post('/api/storage-admin/unprocessed/', doc).then(function () {
        self.initData()
        alert('Заявка отправлена')
      }).catch(function (err) {
        alert('Ошибка при отправке заявки')
        console.log(err)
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

  },
  computed: {
  },

}
</script>

<style>
.width-auto {
  width: auto !important;
}
.btn.btn-sm.btn-info .fa.fa-save {
  padding: 0 0.1rem;
}
</style>
