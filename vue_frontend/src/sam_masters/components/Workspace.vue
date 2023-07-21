<template>
  <div class="container">
    <div class="row">
      <div class="col-6 h500">

        <button class="btn btn-outline-secondary mr-2 mt-1"
                :class="c!==currentCategory ? 'btn-default': 'btn-success'"
                v-for="(c, idx) in categories"
                v-bind:key="idx" v-text="c.name"
                @click="setCategory(c)"
        ></button>
      </div>
      <div class="col-6 h500">
        <div class="row">
          <div class="col-12">
             <autocomplete
            :search="searchProduct"
            placeholder="Наименование товара"
            aria-label="Наименование товара"
            :get-result-value="getProductSearchValue"
            @submit="onProductSelect"

        ></autocomplete>
          </div>
        </div>
        <button v-for="p in categoryProducts" v-text="p.sku"
                class="btn btn-outline-secondary
              btn-sm mr-1 mt-1" :key="p.id" @click="addItem(p)"
        ></button>
      </div>
    </div>
    <div class="row">
      <div class="col-1 btn-group btn-group-toggle">
        <label class="btn btn-secondary" :class="showOrder?'active': ''">
          <input v-model="showOrder"
                 type="radio" name="radios-btn-default"
                 class="" :value="true"><span>Заказ</span></label>
        <label class="btn btn-secondary" :class="showOrder?'': 'active'"  >
          <input
                 type="radio" name="radios-btn-default"
                 class="" :value="false" v-model="showOrder"><span>Отчет</span>
        </label>
      </div>
    </div>
    <div class="row mt-5"  v-if="showOrder">
      <div class="form-group col-12">
        <autocomplete
            :search="searchClient"
            placeholder="Укажите название или УНП юридического лица"
            aria-label="Укажите название или УНП юридического лица"
            :get-result-value="getClientSearchValue"
            @submit="onClientSelect"

        ></autocomplete>
      </div>
    </div>

    <div class="row" v-if="showOrder">
      <div class="form-group">
        <div class="form-check-inline">
          <label class="form-check-label">
            <input type="radio" v-model="order.paymentType"
                   name="payment-type"
                   class="form-check-input" value="N">Наличные</label>
        </div>
        <div class="form-check-inline">
          <label class="form-check-label">
            <input type="radio" v-model="order.paymentType"
                   name="payment-type"
                   class="form-check-input" value="B">Безналичный</label>
        </div>
        <div class="form-check-inline">
          <label class="form-check-label">
            <input type="radio" v-model="order.paymentType"
                   name="payment-type"
                   class="form-check-input" value="K">Карточка</label>
        </div>
      </div>
    </div>
    <div class="row" v-if="showOrder">
      <div class="col-12">
        <table class="table table-condensed">
          <thead>
          <tr>
            <th>№</th>
            <th>Артикул</th>
            <th>Кол-во</th>
            <th>Касса 1</th>
            <th>Касса 2</th>
            <th>#</th>
          </tr>
          </thead>
          <tbody v-if="order.items.length > 0">
          <tr v-for="(item, idx) in order.items" :key="idx">
            <td>{{ idx + 1 }}</td>
            <td>
              <div>{{ item.product.sku }}</div>
              <!--
              <div class="form-check-inline">
                <label  class="form-check-label">
                  <input type="radio" v-model="item.priceType.value"
                         :name="'priceType-'+idx"
                         class="form-check-input"
                         value="S">Стандарт</label>
              </div>
              <div class="form-check-inline">
                <label class="form-check-label">
                  <input type="radio"  v-model="item.priceType.value"
                         :name="'priceType-'+idx"
                         class="form-check-input" value="D">Скидка</label>
              </div>
              <div class="form-check-inline">
                <label class="form-check-label">
                  <input type="radio"  v-model="item.priceType.value"
                         :name="'priceType-'+idx"
                         class="form-check-input" value="D2">Скидка2 </label>
              </div>
              -->
            </td>
            <td>
              <div class="form-group-sm">
                <input v-model="item.qty" type="number" class="form-control">
              </div>
            </td>
            <td>

              <div class="form-group-sm">
                <span v-if="item.priceType.value === 'S'">{{ item.price1 }}</span>
                <span v-if="item.priceType.value === 'D'">
                  {{ item.price1_d }}/{{ item.price2_d }}</span>
                <span v-if="item.priceType.value === 'D2'">
                  {{ item.price1_d2 }}</span>
              </div>
            </td>
            <td>
              <span v-if="item.priceType.value === 'S'">{{ item.price2 }}</span>
              <span v-if="item.priceType.value === 'D'">
                  {{ item.price2_d }}</span>
              <span v-if="item.priceType.value === 'D2'">
                  {{ item.price2_d2 }}</span>

            </td>
            <td>
              <button class="btn btn-sm btn-danger" @click="delItem(idx)">
                <i class="fa fa-trash"></i>
              </button>
            </td>
          </tr>
          </tbody>
          <tbody v-else>
          <tr>
            <td colspan="5">Добавьте товар/услугу</td>
          </tr>
          </tbody>
          <thead v-if="order.items.length > 0">
          <tr>
            <th colspan="3">Итого</th>
            <th colspan="2">{{ orderTotal }}</th>
          </tr>
          </thead>
        </table>
      </div>

    </div>
    <div class="row" v-if="showOrder">
      <div class="col-12 text-right">
        <button class="btn btn-primary btn-lg" @click="saveOrder()">Сохранить</button>
      </div>
    </div>
    <div class="row " v-if="!showOrder">
      <div class="col-2 form-group">
        <input type="date" class="form-control" v-model="dateFrom">
      </div>
      <div class="col-2 form-group">
        <input type="date" class="form-control" v-model="dateTo">
      </div>
      <div class="col-2">
        <button class="btn-sm btn btn-secondary" @click="getReport()">
          Обновить отчет
        </button>
      </div>
    </div>
    <div class="row" v-if="!showOrder && report">
      <div class="col-12">
        <table class="table table-condensed table-sm">
          <thead>
          <tr>
            <th colspan="5"></th>
            <th colspan="2" class="text-center">Касса 1</th>
            <th colspan="2"  class="text-center">Касса 2</th>
          </tr>
          <tr>
            <th>№</th>
            <th>Дата</th>
            <th>Наименование</th>
            <th>Тип</th>
            <th>Кол-во</th>
            <th>Цена</th>
            <th>Сумма</th>
            <th>Цена</th>
            <th>Сумма</th>
          </tr>
          </thead>
          <tbody v-if="report.items.length > 0">
          <tr v-for="(item, idx) in report.items" :key="idx">
            <td>{{ idx+1 }}</td>
            <td>{{ formatDate(item.ts) }}</td>
            <td>{{ item.name }}</td>
            <td><span v-if="item.type==='G'">Товар</span>
              <span v-else>Услуга</span></td>
            <td>{{ item.quantity }}</td>
            <td>{{ item.price1 }}</td>
            <td>{{ item.sub_total1 }}</td>
            <td>{{ item.price2 }}</td>
            <td>{{ item.sub_total2 }}</td>
          </tr>
          </tbody>
          <tbody v-if="report.items.length === 0">
          <tr>
            <td colspan="6">Нет продаж</td>
          </tr>
          </tbody>
          <tfoot>
          <tr>
            <td colspan="6">Итого</td>
            <td>{{ report.total1 }}</td>
            <td>&nbsp;</td>
            <td>{{ report.total2 }}</td>
          </tr>
          <tr>
            <td colspan="6">Итого нал</td>
            <td>{{ report.cacheTotal }}</td>
          </tr>
          <tr>
            <td colspan="6">Итого карта</td>
            <td>{{ report.cardTotal }}</td>
          </tr>
          <tr>
            <td colspan="6">Итого безнал</td>
            <td>{{ report.bankTotal }}</td>
          </tr>
          </tfoot>
        </table>
      </div>
    </div>
  </div>

</template>

<script>
const categories = JSON.parse(document.getElementById('key-types').innerText)
// const products = JSON.parse(document.getElementById('AllProducts').innerText)
const productX = {}
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
const moment = require('moment');
import Autocomplete from '@trevoreyre/autocomplete-vue'
import '@trevoreyre/autocomplete-vue/dist/style.css'

const priceTypes = [
  {value: 'S', label: 'Стандарт'},
  {value: 'D', label: 'Скидка'},
  {value: 'D2', label: 'Скидка2'},
]
// products.forEach(function (p) {
//   productX[p.id] = p
// })
export default {
  name: 'Workspace',
  components: {Autocomplete},
  data() {
    return {
      client: null,

      staticRoot: '',
      categories: categories,
      currentCategory: null,
      categoryProducts: [],
      productX: {},
      order: {
        paymentType: 'N',
        client: null,
        items: []
      },
      priceTypes: priceTypes,
      showOrder: true,
      dateFrom: moment().format('YYYY-MM-DD'),
      dateTo: moment().format('YYYY-MM-DD'),
      report: null,
      selected: true,
      options: [
        {text: 'Заказ', value: true},
        {text: 'Отчет', value: false}
      ],
      searchedProducts:[]
    }
  },
  mounted() {
    this.productsX = productX
  },
  methods: {
    setCategory: function (category) {
      this.currentCategory = category;
      let self = this;
      axios.get(`/api/category/${self.currentCategory.id}/products/`).then(function (resp) {
        console.log(resp)
        self.categoryProducts = resp.data;
      }).catch(function (err) {
        console.log(err)
      })
    },
    formatDate(value) {
      return moment(value).format('DD.MM.YYYY kk:mm:ss')
    },
    addItem: function (item) {
      console.log(this.order)
      console.log(item)
      let default_type = this.priceTypes[0];
      let price1 = item.price1
      let price2 = item.price2
      this.order.items.push({
        product: item, qty: 0, priceType: default_type,
        price1: price1, price2: price2
      })
    },
    removeItem: (idx) => {
      this.order.items.splice(idx, 1);
    },
    saveOrder: function () {
      let postData = {
        client: this.client,
        order: {
          payment_type: this.order.paymentType,
          items: []
        }
      }
      for (let c = 0; c < this.order.items.length; c++) {
        postData.order.items.push({
          product: this.order.items[c].product.id,
          qty: this.order.items[c].qty,
          priceType: this.order.items[c].priceType.value
        })
      }
      let self = this;
      axios.post('/api/orders/save/', postData).then(function (resp) {
        console.log(resp)
        self.order = {
          paymentType: 'N',
          client: null,
          items: []
        };
        self.client = null
        alert('Заказ сохранен')
      }).catch(function (error) {
        if (error.response) {
          if (error.response.data.errors.indexOf('items') !== -1) {
            alert('Нулевое количества')
          }

          // if (data.items !== undefined){
          //   alert('Пустой заказ')
          // }
        }
      })
    },
    getReport: function () {
      let self = this;
      let dateFrom = moment(self.dateFrom).format('YYYY-MM-DD');
      let dateTo = moment(self.dateTo).format('YYYY-MM-DD');
      axios.get(`/api/shop/report/?dateFrom=${dateFrom}&dateTo=${dateTo}`).then(function (resp) {
        console.log(resp.data)
        self.report = resp.data
      }).catch(function (err) {
        console.log(err)
      })
    },
    getClientSearchValue(result) {
      return result.unp + ' ' + result.name
    },
    searchClient(input) {
      if (!input) {
        this.client = null
        this.order.client = null
      }
      const url = `/api/org-client-search/?q=${encodeURI(input)}`
      return new Promise((resolve) => {
        if (input.length < 3) {
          return resolve([])
        }
        axios.get(url).then(function (resp) {
          resolve(resp.data)
        }).catch(function (err) {
          console.log(err)
        })
      })
    },
    onClientSelect(result) {
      this.client = result
    },
    delItem(idx){
      console.log(idx)
      this.order.items.splice(idx, 1);
    },
    onProductSelect(item){
      this.addItem(item)
    },
    getProductSearchValue(result){
      return result.sku
    },
    searchProduct(input){
      let self = this
      if(!input){
        self.searchedProducts = []
      }
      const url = `/api/product-search/?q=${encodeURI(input)}`
      return new Promise((resolve)=> {
        if(input.length<3){
          return resolve([])
        }
        axios.get(url).then(function (res) {
          return resolve(res.data)

        }).catch(function (err) {
          console.log(err)
        })
      })

    }
  },
  computed: {
    orderTotal: function () {
      let total1 = 0;
      let total2 = 0;
      let price1 = 0;
      let price2 = 0;
      let item
      for (let c = 0; c < this.order.items.length; c++) {
        item = this.order.items[c]
        if (item.priceType.value == 'S') {
          price1 = item.price1
          price2 = item.price2
        } else if (item.priceType.value == 'D') {
          price1 = item.price1_d
          price2 = item.price2_d
        } else if (item.priceType.value == 'D2') {
          price1 = item.price1_d2
          price2 = item.price2_d2
        }

        total1 += price1 * item.qty
        total2 += price2 * item.qty
      }
      return [total1, total2]
    }
  },

}
</script>

<style scoped>
.h500 {
  height: 500px;
  overflow-y: scroll;
}

</style>
