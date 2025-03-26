<template>
  <div class="container">
    <div class="row mb-3">
      <div class="col-12 ">
        <button class="btn btn-sm btn-secondary"
                v-text="(!showSelect? 'Показать':'Скрыть') + ' рабочую область'"
                @click="showSelect=!showSelect"
        ></button>
      </div>
    </div>
    <div class="row" v-if="showSelect">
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
                <button class="btn btn-outline-secondary mr-2 mt-1 btn-sm"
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

          </div>
          <div class="tab-pane fade" id="nav-sales" role="tabpanel"
               aria-labelledby="nav-sales-tab">
            <div class="col-12 h400">
              <table class="table table-condensed table-sm table-responsive">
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
                  <td>{{ idx + 1 }}</td>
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
    <div class="row">
      <h5 class="text-danger">Заявка будет отправлена {{ nextSunday() }} в 19:15</h5>
    </div>
    <div class="row mb-5">
      <div class="col-12">
        <vue-bootstrap-autocomplete
            ref="productSearch"
            class="product-search"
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
            <th>Кол-во</th>
            <th>Примечание</th>
            <th></th>
          </tr>
          </thead>
          <tbody>
          <tr v-for="(x, idx) in request.items" :key="idx">
            <td v-text="idx+1"></td>
            <td v-text="x.item.group_name"></td>
            <td v-text="x.item.sku"></td>
            <td class="form-group qty">
              <input v-model="x.qty" type="number" step="1" min="0" class="form-control form-control-sm">
            </td>
            <td class="form-group">
              <input type="text" v-model="x.comment" class="form-control form-control-sm">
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
import {debounce} from "lodash";

const categories = JSON.parse(document.getElementById('key-types').innerText)
// const products = JSON.parse(document.getElementById('AllProducts').innerText)
// const productX = {}
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
import VueBootstrapAutocomplete from '@vue-bootstrap-components/vue-bootstrap-autocomplete';

const moment = require('moment');
// import { HotTable, HotColumn } from '@handsontable/vue';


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

function getNextSunday(date = new Date()) {
  const dateCopy = new Date(date.getTime());

  const nextSunday = new Date(
      dateCopy.setDate(
          dateCopy.getDate() + ((7 - dateCopy.getDay()) % 7 || 7),
      ),
  );

  return nextSunday;
}

export default {
  name: 'ProductsRequest',
  components: {VueBootstrapAutocomplete},
  data() {
    return {
      categories: categories,
      currentCategory: null,
      categoryProducts: null,
      lastSales: [],
      request: initialRequest,
      showSelect: false,
      productsQuery: null,
      searchedProducts: [],


    }
  },
  mounted() {
    let current = JSON.parse(document.getElementById('products-request').innerText)
    if (current) {
      this.request = current
    }
    let sales = JSON.parse(document.getElementById('last-sales').innerText)
    if (sales) {
      this.lastSales = sales
    }
  },
  methods: {
    setCategory: function (category) {
      this.currentCategory = category;
      let self = this;
      axios.get(`/api/category/${self.currentCategory.id}/products/`, {
        params: {
          shopOnly: true,
        },
      }).then(function (resp) {
        console.log(resp)
        self.categoryProducts = resp.data;
      }).catch(function (err) {
        console.log(err)
      })
    },
    addItem(item) {
      this.request.items.push({qty: 1, item: item, comment: null})
    },
    delItem(idx) {
      this.request.items.splice(idx, 1)
    },
    getProductSearchValue(result) {
      return result.sku
    },
    onProductSelect(item) {
      this.request.items.push({qty: 1, item: item, comment: null})
      this.productsQuery = null
    },
    searchProduct: debounce(function () {
      let self = this
      if (!self.productsQuery) {
        self.searchedProducts = []
      }
      const url = `/api/product-search/?q=${encodeURI(self.productsQuery)}&area=workspace`
      axios.get(url).then(function (resp) {
        self.searchedProducts = resp.data
      }).catch(function (err) {
        console.log(err);
      })

    }, 0),

    save() {
      let self = this
      axios.post('/api/products-request/', self.request).then(function (resp) {
        console.log(resp.data)
        self.request = {
          id: null,
          ts: null,
          items: []
        }
        window.location = '/product-request-report/'
      }).catch(function (err) {
        console.log(err)
      })
    },
    nextSunday() {
      return moment(getNextSunday()).format('DD.MM.YYYY')
    }
  },

  computed: {},

}
</script>

<style>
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

.product-search .list-group-item {
  padding-top: 0 !important;
  padding-bottom: 0 !important;
}

.form-group.qty {
  max-width: 5%;
}

.qty input[type=number] {
  max-width: 5em;
}

.table td, .table th {
  padding-right: 10px;
}

.table input {
  height: 22px;
}

</style>
