<template>
<div class="container">
  <div class="row">
    <div class="col-6 h500">

        <button class="btn btn-outline-secondary mr-2 mt-1"
                :class="c!==currentCategory ? 'btn-default': 'btn-success'"
                v-for="(c, idx) in excl_empty"
                v-bind:key="idx" v-text="c.name + '-' + idx"
                @click="setCategory(c)"
        ></button>
    </div>
    <div class="col-6 h500">
      <button v-for="p in categoryProducts" v-text="p.sku"
              class="btn btn-outline-secondary
              btn-sm mr-1 mt-1" :key="p.id" @click="addItem(p)"
      ></button>
    </div>
  </div>
  <div class="row mt-5">
    <div class="form-group col-12">
      <input placeholder="Укажите название или УНП юридического лица" class="form-control">
    </div>
  </div>
  <div class="row">
        <div class="form-group">
      <div class="form-check-inline">
        <label class="form-check-label">
          <input type="radio"  v-model="order.paymentType"
                 name="payment-type"
                 class="form-check-input" value="N">Наличные</label>
      </div>
      <div class="form-check-inline">
        <label class="form-check-label">
          <input type="radio"  v-model="order.paymentType"
                 name="payment-type"
                 class="form-check-input" value="B">Безналичный</label>
      </div>
      <div class="form-check-inline">
        <label class="form-check-label">
          <input type="radio"  v-model="order.paymentType"
                 name="payment-type"
                 class="form-check-input" value="K">Карточка</label>
      </div>
    </div>

  </div>
  <div class="row">
    <div class="col-12" >
      <table class="table table-condensed">
        <thead>
          <tr>
            <th>№</th>
            <th>Артикул</th>
            <th>Кол-во</th>
            <th>Цена</th>
            <th>#</th>
          </tr>
        </thead>
        <tbody v-if="order.items.length > 0">
          <tr v-for="(item, idx) in order.items" :key="idx">
            <td>{{idx+1}}</td>
            <td>{{item.product.sku}}</td>
            <td>
              <div class="form-group-sm">
                <input v-model="item.qty" type="number" class="form-control">
              </div>
            </td>
            <td>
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
              <div class="form-group-sm">
                {{item.product.prices[item.priceType.value]}}

              </div>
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
            <th colspan="2">{{orderTotal}}</th>
          </tr>
        </thead>
      </table>
    </div>

  </div>
  <div class="row">
    <div class="col-12 text-right">
      <button class="btn btn-primary btn-lg" @click="saveOrder()">Сохранить</button>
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
    data () {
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
      addItem: function (item) {
        console.log(this.order)
        console.log(item)
        let default_type = this.priceTypes[0];
        let price = item.prices[default_type.value]
        this.order.items.push({
          product: item, qty: 0, priceType: default_type,
          price: price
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
            paymentType: null,
            client: null,
            items: []
          };
          alert('Заказ сохранен')
        }).catch(function (error) {
          if (error.response) {
            if(error.response.data.errors.indexOf('items') !== -1){
              alert('Нулевое количества')
            }

            // if (data.items !== undefined){
            //   alert('Пустой заказ')
            // }
          }
        })


      },
    },
    computed : {
      excl_empty: function () {
        let ret = []
        this.categories.forEach(function (el) {
          if(el.products.length > 0) {
            ret.push(el)
          }
        });
        return ret
      },
      orderTotal: function () {
        let total = 0;
        let price = 0;
        let item

        for(let c=0;c<this.order.items.length;c++){
          item = this.order.items[c]
          price = item.product.prices[item.priceType.value]
          total += price * item.qty
        }
        return total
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
