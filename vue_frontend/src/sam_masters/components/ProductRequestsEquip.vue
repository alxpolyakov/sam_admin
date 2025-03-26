<template>
  <div class="container-fluid">
    <div class="row mb-1">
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
      <div class="col-3 text-right">
        <a target="_blank" title="Скачать в эксель"
           :href="downloadURL" class="btn btn-secondary">
          Скачать</a>
        &nbsp;
        <button v-if="fromSupplier" class="btn btn-secondary" @click="sendMail()">Отправить заявку</button>
      </div>
    </div>
    <div class="row">
       <div class="accordion col-12 d-inline-block" id="accordionExample">
        <div class="card" v-for="(doc, idx) in documents" :key="doc.id"
             >
            <div class="card-header" data-toggle="collapse"
                 :data-target="'#collapse-'+doc.id"
                 :aria-expanded="(idx==0)?true:false"
                 :class="doc.accepted_at === null ?'':'bg-light-green'"
            >
                <h6 class="title">
                  Заявка №{{doc.id}} от {{ formatDate(doc.ts) }}
                  <span v-if="doc.is_equipped" v-text="'(скомплектовано) '"></span>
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
                <div class="card-body d-flex ">
                  <div class="p-2">
                    <div class="row mb-1">
                      <div class="col-7 form-check" v-if="doc.supplier_orders.length===0">
                        <input type="checkbox" :value="doc.id" v-model="orderedDocs" class="form-check-input" :id="`ordered-doc-${doc.id}`">
                        <div v-if="fromSupplier">
                          <label class="form-check-label" :for="`ordered-doc-${doc.id}`">Добавить в заявку для поставщика</label>
                        </div>
                      </div>
                      <div class="col-7" v-if="doc.supplier_orders.length!==0">
                        <div v-for="o in doc.supplier_orders" :key="o.id" v-text="`Заявка №${o.id} от ${formatDate(o.ts)} поставщик ${o.supplier.name}`"></div>
                      </div>
                      <div class="text-right col-5">
                        <button v-if="newOnly && doc.is_equipped"
                                @click="sendToShop(doc)" class="btn btn-sm btn-info">Отгрузить</button>
                        <button v-if="!doc.is_equipped" @click="equip(doc)"  class="btn btn-sm btn-info">Скомплектовать</button>
                      </div>
                    </div>

                    <table class="table table-sm table-condensed width-auto">
                      <thead>
                        <tr>
                          <th>№</th>
                          <th>Группа</th>
                          <th>Артикул</th>
                          <th>Кол-во</th>
                          <th>Мастер</th>
                          <th>Примечание</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr v-for="(x, idx) in doc.items" :key="x.id" :class="x.item.stock_only?'item-store':'item-supplier'">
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
                          </td>
                          <td>{{x.user_name}}</td>
                          <td>
                            <div class="form-group form-group-sm mb-0" v-if="doc.can_edit_qty">
                              <input type="text" v-model="x.comment" class="form-control form-control-xs">
                            </div>
                            <span v-if="!doc.can_edit_qty">{{x.comment}}</span>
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
  name: 'ProductRequestsEquip',
  components: {},
  props: {
    newOnly: null,
    fromStorage: null,
    from_supplier: null
  },

  data() {
    return {
      staticRoot: '',
      categories: categories,
      documents: [],
      dateFrom: moment().subtract(1, 'M').format('YYYY-MM-DD'),
      dateTo:  moment().format('YYYY-MM-DD'),
      sourceURL: null,
      orderedDocs: [],
      fromSupplier: null,
      downloadURL: null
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
      if (self.from_supplier === 'false') {
        self.fromSupplier = false
      } else {
        self.fromSupplier = true
      }
      let url
      // self.dateFrom = new Date().getDate()
      let  dateFrom = moment(self.dateFrom).format('YYYY-MM-DD')
      let dateTo =  moment(self.dateTo).format('YYYY-MM-DD')
      if (self.newOnly) {
        if(!self.toStorage){
          url = '/api/storage-admin/unprocessed/'
        }
      } else {
        if(self.fromSupplier){
          url = `/api/storage-admin/from-supplier/?dateFrom=${dateFrom}&dateTo=${dateTo}`
          self.downloadURL = `/api/storage-admin/supplier-requests/?dateFrom=${dateFrom}&dateTo=${dateTo}&excel=1`
        } else {
          url = `/api/storage-admin/from-storage/?dateFrom=${dateFrom}&dateTo=${dateTo}`
          self.downloadURL = `/api/storage-admin/storage-requests/?dateFrom=${dateFrom}&dateTo=${dateTo}&excel=1`
        }

      }
      axios.get(url).then(function (resp) {
        self.orderedDocs = resp.data.documents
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
      if(doc.equip === undefined){
        doc.equip = false
      }
      let self = this
      axios.post('/api/storage-admin/unprocessed/', doc).then(function () {
        self.initData()
        alert('Заявка отправлена')
      }).catch(function (err) {
        alert('Ошибка при отправке заявки')
        console.log(err)
      })
    },
    equip(doc){
      doc.equip = true
      this.sendToShop(doc)
    },
    sendMail(){
      let data = {
        dateFrom: this.dateFrom,
        dateTo: this.dateTo,
        documents: this.orderedDocs
      }
      let self = this
      axios.post(`/api/storage-admin/mail-suppliers/`, data).then(function () {
        self.initData()
      }).catch(function (err) {
        console.log(err);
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

tr.item-supplier td {
  background: #ffdf7e;
}
tr.item-store td {
  background: darkseagreen;
}
</style>
