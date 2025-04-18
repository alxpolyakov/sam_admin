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

    <h6 class="">Позиции для Заявки <span v-if="request.document_id">
      №{{ request.document_id }} от {{ request.ts ? moment(request.ts).format('DD.MM.YYYY HH:mm') : '' }}
    </span>
      <button class="btn btn-primary float-right" :disabled="request.items.length === 0" @click="save()">Отправить
      </button>
    </h6>
    <div class="row mb-5" v-if="request.items.length > 0">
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
    <div class="row mb-5" v-else>
      <div class="col-12">
        <p style="color: #c6c8ca">Список пуст. Добавьте товары с помощью поиска выше или выбрав из списка.</p>
      </div>
    </div>

  </div>

</template>

<script>
import {debounce} from "lodash";
import moment from 'moment';
import NProgress from 'nprogress';
import 'nprogress/nprogress.css';

const categories = JSON.parse(document.getElementById('key-types').innerText)
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
import VueBootstrapAutocomplete from '@vue-bootstrap-components/vue-bootstrap-autocomplete';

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
      moment: moment,
      categories: categories,
      currentCategory: null,
      categoryProducts: null,
      lastSales: [],
      request: {
        id: null,
        document_id: null,
        ts: null,
        items: []
      },
      showSelect: false,
      productsQuery: null,
      searchedProducts: [],
    }
  },
  mounted() {
    let current = JSON.parse(document.getElementById('products-request').innerText)
    if (current) {
      // Сохраняем только document_id и ts, items оставляем пустым
      this.request.document_id = current.document_id
      this.request.ts = current.ts
    }
    let sales = JSON.parse(document.getElementById('last-sales').innerText)
    if (sales) {
      this.lastSales = sales
    }
  },
  methods: {

    setCategory: function (category) {
      NProgress.start();
      this.currentCategory = category;
      let self = this;
      axios.get(`/api/category/${self.currentCategory.id}/products/`, {
        params: {
          shopOnly: true,
        },

      }).then(function (resp) {
        NProgress.done();
        console.log(resp)
        self.categoryProducts = resp.data;
      }).catch(function (err) {
        console.log(err)
        self.$awn.alert(err.response.data)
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
      NProgress.start();
      let self = this
      axios.post('/api/products-request/', self.request).then(function (resp) {
        console.log(resp.data)
        NProgress.done();
        self.$awn.success('Данные успешно сохранены')
        self.request = {
          id: null,
          document_id: null,
          ts: null,
          items: []
        }
        NProgress.start();
        window.location = '/product-request-report/'
        NProgress.done();
      }).catch(function (err) {
        console.log(err)
        self.$awn.alert(err.response.data)
      })
    },
    nextSunday() {
      return moment(getNextSunday()).format('DD.MM.YYYY')
    }
  },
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