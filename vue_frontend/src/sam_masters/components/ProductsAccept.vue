<template>
  <div class="container-fluid">
    <div class="row">
      <div class="col-12 ">
        <button class="btn btn-sm btn-secondary"
                v-text="(!showSelect? 'Показать':'Скрыть') + ' рабочую область'"
                @click="showSelect=!showSelect"
        ></button>
      </div>
    </div>
    <div class="row" v-if="showSelect">
      <div class="col-6 h500 btn-group-xs">
        <button class="btn btn-outline-secondary mr-2 mt-1 btn-sm"
                :class="c!==currentCategory ? 'btn-default': 'btn-success'"
                v-for="(c, idx) in categories"
                v-bind:key="idx" v-text="c.name"
                @click="setCategory(c)"
        ></button>
      </div>
      <div class="col-6 h500">
        <button v-for="p in categoryProducts"
                v-text="`${p.sku}${!p.is_unlimited ? ` [${p.shop_stock} шт]` : ''}`"
                class="btn btn-outline-secondary
              btn-sm mr-1 mt-1" :key="p.id" @click="addItem(p)"
        ></button>
      </div>
    </div>
    <div class="row">
      <div class="col-7 product-search mt-3 mb-3">
        <vue-bootstrap-autocomplete
            ref="productSearch"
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
              <small class="ml-4 gray small" v-if="data.is_unlimited === false"
                     v-text="`${data.shop_stock} шт`"></small>
              <span class="ml-4" v-html="htmlText"></span>
              <small class="ml-4 gray" v-text="data.group_name"></small>
            </div>
          </template>
        </vue-bootstrap-autocomplete>
      </div>
      <div class="col-2" v-if="items.length > 0">
        <button class="btn btn-primary" @click="saveAccept()">Сохранить</button>
      </div>
    </div>
    <div class="row" v-if="items.length">
      <div class="col-12">
        <table class="table table-condensed table-sm table-responsive">
          <thead>
          <tr>
            <th>№</th>
            <th>Группа</th>
            <th>Наименование</th>
            <th>Склад</th>
            <th>Кол-во</th>
            <th></th>
          </tr>
          </thead>
          <tbody>
          <tr v-for="(x, idx) in items" :key="idx">
            <td>{{ idx + 1 }}</td>
            <td>{{ x.product.group_name }}</td>
            <td>{{ x.product.sku }}</td>
            <td>{{ x.product.shop_stock }}</td>
            <td>
              <div class="form-group form-group-sm mb-0 w-5em">
                <input type="number" class="form-control form-control-sm"
                       min="1"
                       step="1" v-model="x.qty">
              </div>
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
// const moment = require('moment');
import VueBootstrapAutocomplete from '@vue-bootstrap-components/vue-bootstrap-autocomplete';
import {debounce} from 'lodash';
import NProgress from 'nprogress';
import 'nprogress/nprogress.css';

const categories = JSON.parse(document.getElementById('key-types').innerText)
// const products = JSON.parse(document.getElementById('AllProducts').innerText)
// const productX = {}
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';

let _categories = []
categories.forEach(function (c) {
  if (!c.is_internal) {
    _categories.push(c)
  }
})

export default {
  name: 'ProductsAccept',
  components: {VueBootstrapAutocomplete},
  data() {
    return {
      showSelect: false,
      staticRoot: '',
      categories: categories,
      productRequests: [],
      currentCategory: null,
      categoryProducts: [],
      productsQuery: null,
      selectedProduct: null,
      searchedProducts: [],
      items: []


    }
  },
  mounted() {

  },
  methods: {
    setCategory: function (category) {
      NProgress.start();
      this.currentCategory = category;
      let self = this;
      axios.get(`/api/category/${self.currentCategory.id}/products/?shopOnly=true`).then(function (resp) {
        NProgress.done();
        console.log(resp)
        self.categoryProducts = resp.data;
      }).catch(function (err) {
        console.log(err)
      })
    },
    onProductSelect(item) {
      const isDuplicate = this.items.some(i => i.product.id === item.id);
      if (isDuplicate) {
        this.$awn.warning("Этот товар уже добавлен!");
        return;
      }

      this.items.push({
        product: item,
        qty: 1
      });
      this.productsQuery = null;
      this.$awn.success("Товар добавлен!");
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
    delItem(idx) {
      this.items.splice(idx, 1);
      this.$awn.info("Товар удалён из списка");
    },
    addItem(item) {
      const isDuplicate = this.items.some(i => i.product.id === item.id);
      if (isDuplicate) {
        this.$awn.warning("Этот товар уже добавлен!");
        return;
      }

      this.items.push({
        product: item,
        qty: 1
      });
      this.$awn.success("Товар добавлен!");
    },
    saveAccept() {
      if (this.items.length === 0) {
        this.$awn.alert("Нет товаров для сохранения!");
        return;
      }

      let data = [];
      let self = this;

      self.items.forEach(function (el) {
        data.push({id: el.product.id, qty: el.qty});
      });

      NProgress.start();
      axios.post('/api/products-accept/', data)
          .then(function (resp) {
            if (resp.data) {
              self.items = [];
              self.$awn.success('Продукция добавлена в мастерскую');

              // Обновляем данные о продукции
              self.updateProductData();
            }
          })
          .catch(function (err) {
            console.log(err);
            self.$awn.alert('Ошибка при сохранении: ' + (err.response?.data || err.message));
          })
          .finally(() => {
            NProgress.done();
          });
    },

    updateProductData() {
      // Если открыта категория - обновляем ее продукты
      if (this.currentCategory) {
        this.setCategory(this.currentCategory);
      }

      // Обновляем результаты поиска, если был запрос
      if (this.productsQuery) {
        this.searchProduct();
      }
    },

  },
  computed: {},

}
</script>
<style>
.table td, .table th {
  padding-right: 10px;
}
</style>