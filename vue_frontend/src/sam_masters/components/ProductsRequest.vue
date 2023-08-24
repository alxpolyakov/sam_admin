<template>
  <div class="container">
    <div class="row">
      <div class="col-12">
        <nav>
          <ul class="nav nav-tabs " id="nav-tab" role="tablist">
            <li class="nav-item col-6">
              <a class="nav-link active" id="nav-products-tab" data-toggle="tab"
                 data-target="#nav-products" type="button" role="tab"
                 aria-controls="nav-products"
                 aria-selected="true">Продукция</a>
            </li>
            <li class="nav-item col-6">
              <a class="nav-link" id="nav-sales-tab" data-toggle="tab"
                 data-target="#nav-sales" type="button" role="tab"
                 aria-controls="nav-sales"
                 aria-selected="false">Продажи</a>
            </li>
          </ul>
        </nav>
        <div class="tab-content" id="nav-tabContent">
          <div class="tab-pane fade show active" id="nav-products"
               role="tabpanel" aria-labelledby="nav-products-tab">
            <div class="row mb-5">
              <div class="col-6 h400">
                <button class="btn btn-sm btn-secondary mr-2 mt-1"
                        :class="c!==currentCategory ? 'btn-default': 'btn-success'"
                        v-for="(c, idx) in categories"
                        v-bind:key="idx" v-text="c.name"
                        @click="setCategory(c)"
                ></button>
              </div>
              <div class="col-6 h400 btn-group-xs">
                <button v-for="p in categoryProducts" v-text="p.sku"
                        class="btn btn-outline-secondary
              btn-sm mr-1 mt-1" :key="p.id" @click="addItem(p)"
                ></button>
              </div>
            </div>
            <div class="row mb-5">
              <div class="col-12">
                <autocomplete
                    :search="searchProduct"
                    placeholder="Наименование товара"
                    aria-label="Наименование товара"
                    :get-result-value="getProductSearchValue"
                    @submit="addItem"

                ></autocomplete>
              </div>
            </div>
          </div>
          <div class="tab-pane fade" id="nav-sales" role="tabpanel"
               aria-labelledby="nav-sales-tab">
            <div class="col-12 h400">
              <table class="table table-condensed">
                <thead>
                  <tr>
                    <th>№</th>
                    <th>Группа</th>
                    <th>Артикул</th>
                    <th>Расход</th>
                    <th>Остаток</th>
                    <th>#</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(x, idx) in lastSales" :key="x.id">
                    <td>{{idx+1}}</td>
                    <td v-text="x.group_name"></td>
                    <td v-text="x.sku"></td>
                    <td v-text="x.sold_qty"></td>
                    <td v-text="x.in_stock"></td>
                    <td>
                      <button class="btn btn-secondary btn-sm" @click="addItem(x)">
                        +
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

    <h3 class="">Заявка <span v-if="request.id">{{ request.id }}</span>
      <button class="btn btn-primary float-right " @click="save()">Отправить</button>
    </h3>
    <div class="row mb-5">
      <div class="col-12">
        <table class="table table-condensed table-sm">
          <thead>
          <tr>
            <th>№</th>
            <th>Группа</th>
            <th>Наименование</th>
            <th>Кол</th>
            <th></th>
          </tr>
          </thead>
          <tbody>
          <tr v-for="(x, idx) in request.items" :key="idx">
            <td v-text="idx+1"></td>
            <td v-text="x.item.group_name"></td>
            <td v-text="x.item.sku"></td>
            <td>
              <input v-model="x.qty" type="number" step="1" min="0">
            </td>
            <td>
              <button class="btn btn-sm btn-danger" @click="delItem(idx)">
                <i class="fa fa-trash"></i>
              </button>
            </td>
          </tr>
          </tbody>
        </table>
      </div>

    </div>


  </div>

</template>

<script>
const categories = JSON.parse(document.getElementById('key-types').innerText)
// const products = JSON.parse(document.getElementById('AllProducts').innerText)
// const productX = {}
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
import '@trevoreyre/autocomplete-vue/dist/style.css'

// import { HotTable, HotColumn } from '@handsontable/vue';
import {registerAllModules} from 'handsontable/registry';
import Autocomplete from '@trevoreyre/autocomplete-vue'
import 'handsontable/dist/handsontable.full.css';

import {
  registerCellType, // cell types' registering function
  NumericCellType,
  CheckboxCellType,
} from 'handsontable/cellTypes';

import {
  registerPlugin, // plugins' registering function
  UndoRedo,
} from 'handsontable/plugins';

registerCellType(NumericCellType);
registerCellType(CheckboxCellType)
registerPlugin(UndoRedo);

registerAllModules()


// const priceTypes = [
//   {value: 'S', label: 'Стандарт'},
//   {value: 'D', label: 'Скидка'},
//   {value: 'D2', label: 'Скидка2'},
// ]
// products.forEach(function (p) {
//   productX[p.id] = p
// })
const initialRequest = {
  id: null,
  ts: null,
  items: []
}
export default {
  name: 'ProductsRequest',
  components: {Autocomplete},
  data() {
    return {
      categories: categories,
      currentCategory: null,
      categoryProducts: null,
      lastSales: [],
      request: initialRequest

    }
  },
  mounted() {
    let current = JSON.parse(document.getElementById('products-request').innerText)
    if (current) {
      this.request = current
    }
    let sales = JSON.parse(document.getElementById('last-sales').innerText)
    if(sales){
      this.lastSales = sales
    }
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
    addItem(item) {
      this.request.items.push({qty: 1, item: item})
    },
    delItem(idx) {
      this.request.items.splice(idx, 1)
    },
    getProductSearchValue(result) {
      return result.sku
    },
    searchProduct(input) {
      let self = this
      if (!input) {
        self.searchedProducts = []
      }
      const url = `/api/product-search/?q=${encodeURI(input)}`
      return new Promise((resolve) => {
        if (input.length < 3) {
          return resolve([])
        }
        axios.get(url).then(function (res) {
          return resolve(res.data)

        }).catch(function (err) {
          console.log(err)
        })
      })
    },
    save() {
      let self = this
      axios.post('/api/products-request/', self.request).then(function (resp) {
        console.log(resp.data)
        self.request = {
          id: null,
          ts: null,
          items: []
          }
      }).catch(function (err) {
        console.log(err)
      })
    },
  },

  computed: {},

}
</script>

<style scoped>
.h400 {
  height: 400px;
  overflow-y: scroll;
}
.btn-sm {
  padding: 0 0.2rem !important;
}
.btn-group-xs > .btn-xs {
  padding: 0.1rem 0.1rem !important;
}
</style>
