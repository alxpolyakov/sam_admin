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
                <button v-for="p in categoryProducts"
                        v-text="`${p.sku}${!p.is_unlimited ? ` [${p.shop_stock} шт]` : ''}`"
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
                <tr v-for="(x, idx) in request.items" :key="x.item.id">
                  <td v-text="idx+1"></td>
                  <td v-text="x.item.group_name"></td>
                  <td v-text="x.item.sku"></td>
                  <td class="form-group qty">
                    <input v-model.number="x.qty" type="number" step="1" min="0" class="form-control form-control-sm">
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
              <small class="ml-4 gray small" v-if="data.is_unlimited === false"
                     v-text="`${data.shop_stock} шт`"></small>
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
      <button class="btn btn-primary float-right" @click="save()">Сохранить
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

const initialRequest = {
  id: null,
  ts: null,
  user: null,
  items: [],
  is_received: false,
  user_id: null,
  document_id: null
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
      moment: moment,
      categories: categories,
      currentCategory: null,
      categoryProducts: null,
      lastSales: [],
      request: JSON.parse(JSON.stringify(initialRequest)),
      originalRequest: JSON.parse(JSON.stringify(initialRequest)),
      showSelect: false,
      productsQuery: null,
      searchedProducts: [],
      hasUnsavedChanges: false,
    }
  },
  mounted() {
    let self = this;
    axios.get('/api/products-request/')
        .then(function (response) {
          self.request = response.data;
          // Убедимся, что items всегда массив
          if (!self.request.items) {
            self.request.items = [];
          }
          self.originalRequest = JSON.parse(JSON.stringify(response.data));
        })
        .catch(function (error) {
          console.error(error);
          // Инициализируем request с пустым массивом items при ошибке
          self.request = JSON.parse(JSON.stringify(initialRequest));
          self.request.items = [];
          self.originalRequest = JSON.parse(JSON.stringify(initialRequest));
        });

    let sales = JSON.parse(document.getElementById('last-sales').innerText);
    if (sales) {
      this.lastSales = sales;
    }

    // Добавляем обработчик beforeunload
    window.addEventListener('beforeunload', this.beforeWindowUnload);
  },
  beforeDestroy() {
    // Удаляем обработчик при уничтожении компонента
    window.removeEventListener('beforeunload', this.beforeWindowUnload);
  },
  watch: {
    request: {
      handler() {
        this.hasUnsavedChanges = JSON.stringify(this.request) !== JSON.stringify(this.originalRequest);
      },
      deep: true
    }
  },
  methods: {
    checkForChanges() {
      this.hasUnsavedChanges = JSON.stringify(this.request) !== JSON.stringify(this.originalRequest);
    },
    beforeWindowUnload(e) {
      if (this.hasUnsavedChanges) {
        e.preventDefault();
        e.returnValue = 'У вас есть несохраненные изменения. Вы уверены, что хотите покинуть страницу?';
        return e.returnValue;
      }
    },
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
      if (!this.request.items) {
        this.$set(this.request, 'items', []); // Используем $set для реактивности
      }

      const isAlreadyAdded = this.request.items.some(x => x.item.id === item.id);

      if (isAlreadyAdded) {
        this.$awn.warning("Этот товар уже в заявке!");
        return;
      }

      this.request.items.push({
        qty: 1,
        item: {...item}, // Создаем новый объект
        comment: null
      });
      this.$awn.success("Товар добавлен!");
      this.checkForChanges();
      this.$forceUpdate();
    },

    delItem(idx) {
      this.request.items.splice(idx, 1);
      this.checkForChanges();
      this.$forceUpdate();
    },
    getProductSearchValue(result) {
      return result.sku
    },
    onProductSelect(item) {
      if (!this.request.items) {
        this.request.items = [];
      }

      // Проверка на дубликат
      const isAlreadyAdded = this.request.items.some(
          (x) => x.item.id === item.id
      );

      if (isAlreadyAdded) {
        this.$awn.warning("Этот товар уже в заявке!");
        return;
      }

      this.request.items.push({qty: 1, item: item, comment: null});
      this.$awn.success("Товар добавлен!");
      this.productsQuery = null;
      this.checkForChanges();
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

    loadRequestData() {
      let self = this;
      axios.get('/api/products-request/')
          .then(function (response) {
            self.request = response.data;
            if (!self.request.items) {
              self.request.items = [];
            }
            self.originalRequest = JSON.parse(JSON.stringify(response.data));
            self.hasUnsavedChanges = false;
          })
          .catch(function (error) {
            console.error(error);
          });
    },

    async save() {
      NProgress.start();
      const self = this;
      try {
        const postResponse = await axios.post('/api/products-request/', self.request);
        self.request = postResponse.data;
        self.originalRequest = JSON.parse(JSON.stringify(postResponse.data));
        self.hasUnsavedChanges = false;
        NProgress.done();
        await this.loadRequestData();
        if (postResponse.data.deleted_count > 0) {
          self.$awn.success(`Сохранено, удалено ${postResponse.data.deleted_count} элементов`);
        } else {
          self.$awn.success('Изменения успешно сохранены');
        }
      } catch (error) {
        console.error('Ошибка сохранения:', error);
        self.$awn.alert(error.response?.data?.message || error.message || 'Ошибка при сохранении');
      }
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
