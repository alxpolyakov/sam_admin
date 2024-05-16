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
                  Заявка №{{doc.id}} от {{ formatDate(doc.product_requests[0].ts) }}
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
                  <div class="text-right mb-3" >
                    <button v-if="doc.can_edit_accepted_qty"
                        class="btn btn-sm btn-info"
                    @click="acceptDocument(doc)">Приходовать</button>
                    <button class="btn btn-sm btn-warning" data-toggle="modal" :data-target="'#add-item-modal-'+doc.id">
                      <i class="fa-solid fa-plus"></i>
                    </button>
                    <div class="modal fade" :id="'add-item-modal-'+doc.id" tabindex="-1" role="dialog"
                         :aria-labelledby="'add-item-modal-lbl-'+doc.id" aria-hidden="true">
                      <div class="modal-dialog modal-lg" role="document">
                        <div class="modal-content">
                          <div class="modal-header">
                            <h5 class="modal-title" :id="'#add-item-modal-lbl-'+doc.id"
                                v-text="'Добавить продукт в запрос №'+doc.id"></h5>
                            <button type="button" class="close" data-dismiss="modal" aria-label="Close" @click="resetData()">
                              <span aria-hidden="true">&times;</span>
                            </button>
                          </div>
                          <div class="modal-body text-left">
                            <div class="row">
                              <div class="col-10">
                                <label>Артикул</label>
                                <vue-bootstrap-autocomplete
                                  :ref="'productSearch'+doc.id"
                                  class=""
                                  v-model="productsQuery"
                                  :ieCloseFix="false"
                                  :data="searchedProducts"
                                  :serializer="(item) => item.sku"
                                  :maxMatches="999"
                                  @hit="onProductSelect($event)"
                                  placeholder="Введите артикул заготовки"
                                  @input="searchProduct">
                                <template slot="suggestion" slot-scope="{ data, htmlText }">
                                  <div>
                                    <span class="ml-4" v-html="htmlText"></span>
                                    <small class="ml-4 gray" v-text="data.group_name"></small>
                                  </div>
                                </template>
                              </vue-bootstrap-autocomplete>
                              </div>
                              <div class="col-2 form-group">
                                <label>Кол-во</label>
                                <input type="number" step="1" min="1" class="form-control" v-model="qty">
                              </div>
                            </div>
                            <div class="row">
                              <div class="col-12 form-group">
                                <label>Комментарий</label>
                                <input type="text" class="form-control" v-model="comment">
                              </div>
                            </div>
                            <div class="row">
                              <div class="col-12 text-right">
                                <button class="btn btn-primary" @click="addItem(doc.id, idx)">Добавить</button>
                              </div>
                            </div>

                          </div>
                        </div>
                      </div>
                    </div>
                    &nbsp;
                    <button v-if="doc.can_edit_qty" title="Сохранить количество"
                            @click="updateQty(doc)"
                        class="btn btn-sm btn-info">Сохранить</button>
                  </div>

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
import VueBootstrapAutocomplete from '@vue-bootstrap-components/vue-bootstrap-autocomplete';
import {debounce} from 'lodash';

const moment = require('moment');

const categories = JSON.parse(document.getElementById('key-types').innerText)
// const products = JSON.parse(document.getElementById('AllProducts').innerText)
// const productX = {}
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';

export default {
  name: 'ProductRequestReport',
  components: {VueBootstrapAutocomplete},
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
      productsQuery: null,
      selectedProduct: null,
      qty: 0,
      searchedProducts: [],
      comment: null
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
                // console.log(item)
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
    searchProduct: debounce(function(){
      let self = this
      if(!self.productsQuery){
        self.searchedProducts = []
      }
      const url = `/api/product-search/?q=${encodeURI(self.productsQuery)}&area=workspace`
      axios.get(url).then(function (resp) {
        self.searchedProducts = resp.data
      }).catch(function (err){
        console.log(err);
      })
    }, 0),
    onProductSelect(evt){
      this.selectedProduct = evt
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
    },
    addItem(docID){
      let self = this
      if (this.qty === 0){
        alert('Введите положительное число')
        return
      }
      if (this.selectedProduct === null){
        alert('Укажите продукт')
        return
      }
      let isErr ;
      let data = {
        productID: self.selectedProduct.id,
        qty: self.qty
      }
      axios.post(`/api/product-request/${docID}/add-item/`, data).then(function (resp) {
        // self.documents[idx].items.push(resp.data)
        if (!resp.data.success) {
          isErr = true
          return
        }
        alert('Добавлено')
        self.initData()
      }).catch(function (err) {
        console.log(err)
        isErr = true
        alert('Ошибка')
      })
      if(isErr){
        return;
      }
      this.resetData()
    },
    resetData(){
      this.qty = null
      this.searchedProducts = []
      this.selectedProduct = null
      this.comment = null
      document.querySelector(".modal-backdrop").style.display = "none"
      document.querySelector('.modal.fade.show').style.display = "none"
      document.querySelector('.modal.fade.show').classList.remove("show")
    }
  },
  computed: {
  },

}
</script>

<style scoped>
</style>
