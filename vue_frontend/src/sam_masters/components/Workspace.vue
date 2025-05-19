<template>
  <div class="container-fluid">
    <div class="row">
      <div class="col-auto mb-2"><h4>Рабочее место мастера</h4></div>
      <div class="col-2 mb-2 input-group">
        <input type="date" class="form-control mr-2" v-model="dateFrom">
        <button class="btn btn-secondary btn-sm" @click="getReport()">Показать</button>
      </div>
    </div>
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
        <button
            v-for="p in categoryProducts"
            v-text="`${p.sku}${!p.is_unlimited ? ` [${p.shop_stock} шт]` : ''}`"
            class="btn btn-outline-secondary btn-sm mr-1 mt-1"
            :key="p.id"
            @click="addItem(p)"
        ></button>
      </div>
    </div>


    <div class="row">
      <div class="col-12">

        <div class="form-group mb-2 mt-2 btn-group btn-group-toggle" data-toggle="buttons">
          <label class="btn btn-sm"
                 style="width: 100px"
                 :class="{'btn-info': order.paymentType === 'N', 'btn-outline-info': order.paymentType !== 'N'}">
            <input type="radio"
                   v-model="order.paymentType"
                   name="payment-type"
                   class="d-none" value="N">Наличный
          </label>

          <label class="btn btn-sm"
                 style="width: 100px"
                 :class="{'btn-info': order.paymentType === 'B', 'btn-outline-info': order.paymentType !== 'B'}">
            <input type="radio"
                   v-model="order.paymentType"
                   name="payment-type"
                   class="d-none" value="B">Безналичный
          </label>

          <label class="btn btn-sm"
                 style="width: 100px"
                 :class="{'btn-info': order.paymentType === 'K', 'btn-outline-info': order.paymentType !== 'K'}">
            <input type="radio"
                   v-model="order.paymentType"
                   name="payment-type"
                   class="d-none" value="K">Карточка
          </label>
        </div>
        <div class="row mt-2" v-if="order.paymentType === 'B'">
          <div class="form-group col-5">
            <autocomplete
                :search="searchClient"
                placeholder="Укажите название или УНП юридического лица"
                aria-label="Укажите название или УНП юридического лица"
                :get-result-value="getClientSearchValue"
                @submit="onClientSelect"
            ></autocomplete>
          </div>
        </div>

      </div>
    </div>
    <div class="row">
      <div class="col-5 product-search" style="">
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


            <small class="ml-4 gray small" v-if="data.is_unlimited === false" v-text="`${data.shop_stock} шт`"></small>

            <span class="ml-4" v-html="htmlText"></span>
            <small class="ml-4 gray" v-text="data.group_name"></small>

          </template>
        </vue-bootstrap-autocomplete>
        <div class="row">
          <div class="col-12">
            <div class="btn-group btn-group-toggle mt-2">
              <!-- Стандартная цена -->
              <label
                  v-if="selectedProduct && (selectedProduct.price1 !== undefined || selectedProduct.price2 !== undefined)"
                  class="btn btn-sm"
                  style="width: 100px; font-size: 13px"
                  :class="{'btn-info': order.priceType === 'S', 'btn-outline-info': order.priceType !== 'S'}">
                <input type="radio"
                       v-model="order.priceType"
                       name="priceType"
                       class="d-none"
                       value="S"
                       title="Стандарт">
                {{ (parseFloat(selectedProduct.price1 || 0) + parseFloat(selectedProduct.price2 || 0)).toFixed(2) }}
                <span class="price-type-label">
                  Стандарт
                </span>
              </label>

              <!-- Скидка 1 -->
              <label
                  v-if="selectedProduct && selectedProduct.is_discounted && (selectedProduct.price1_d !== undefined || selectedProduct.price2_d !== undefined)"
                  class="btn btn-sm"
                  style="width: 100px; font-size: 13px"
                  :class="{'btn-info': order.priceType === 'D', 'btn-outline-info': order.priceType !== 'D'}">
                <input type="radio"
                       v-model="order.priceType"
                       name="priceType"
                       class="d-none"
                       value="D"
                       title="Скидка-1">
                {{ (parseFloat(selectedProduct.price1_d || 0) + parseFloat(selectedProduct.price2_d || 0)).toFixed(2) }}
                <span class="price-type-label">
                  Скидка-1
                </span>
              </label>

              <!-- Скидка 2 -->
              <label
                  v-if="selectedProduct && selectedProduct.is_discounted && (selectedProduct.price1_d2 !== undefined || selectedProduct.price2_d2 !== undefined)"
                  class="btn btn-sm"
                  style="width: 100px; font-size: 13px"
                  :class="{'btn-info': order.priceType === 'D2', 'btn-outline-info': order.priceType !== 'D2'}">
                <input type="radio"
                       v-model="order.priceType"
                       name="priceType"
                       class="d-none"
                       value="D2"
                       title="Скидка-2">
                {{
                  (parseFloat(selectedProduct.price1_d2 || 0) + parseFloat(selectedProduct.price2_d2 || 0)).toFixed(2)
                }}
                <span class="price-type-label">
                  Скидка-2
                </span>
              </label>
            </div>
          </div>
        </div>

      </div>

      <div class="col-1">
        <input type="number" min="1" step="1" v-model="order.quantity" class="form-control" style="min-width: 50px">
      </div>

      <div class="col-2">
        <button class="btn btn-primary" @click="saveOrder()">Добавить</button>
      </div>

      <div class="col-1">
        <input type="number" min="1" step="1" v-model="acceptQuantity" class="form-control" style="min-width: 50px">
      </div>

      <div class="col-2">
        <button class="btn btn-primary" @click="acceptOrder()">Приходовать</button>
      </div>


    </div>
    <div class="row mt-3">
      <div class="col-12">
        <table class="table table-striped table-sm table-responsive" style="table-layout: auto; width: 100%;">
          <thead>
          <tr>
            <th>№</th>
            <th></th>
            <th @click="setSort('group_name')" class="sort">
              Группа
              <span v-if="sortBy === 'group_name'">
                  <i v-if="sortDir < 0" class="fa-solid fa-arrow-up"></i>
                  <i v-if="sortDir > 0" class="fa-solid fa-arrow-down"></i>
                </span>
            </th>
            <th @click="setSort('sku')" class="sort">
              Наименование
              <span v-if="sortBy === 'sku'">
                  <i v-if="sortDir < 0" class="fa-solid fa-arrow-up"></i>
                  <i v-if="sortDir > 0" class="fa-solid fa-arrow-down"></i>
                </span>
            </th>
            <th>Секция</th>
            <th>Вид оплаты</th>
            <th>Кол-во</th>
            <th>Цена</th>
            <th>Сумма</th>
            <th>З/п</th>
            <th>Мастер</th>
            <th @click="setSort('ts')" class="sort text-nowrap">Время
              <span v-if="sortBy === 'ts'">
                  <i v-if="sortDir < 0" class="fa-solid fa-arrow-up"></i>
                  <i v-if="sortDir > 0" class="fa-solid fa-arrow-down"></i>
                </span>
            </th>
          </tr>
          </thead>
          <tbody v-if="report && report.orders.length > 0" id="control-products">
          <tr v-for="(item, idx) in report.orders" :key="idx">
            <td style="width: auto; white-space: nowrap;">{{ idx + 1 }}</td>
            <td class="" style="width: auto; white-space: nowrap;">

              <button
                  title="Удалить запись"
                  v-if="is_today(item.ts)"
                  @click="deleteOrder(item)"
                  style="background-color: #dd1144"
              >

                <b>X</b>
              </button>
              <button
                  v-if="item.waste_qty+item.back_qty < item.quantity"
                  style="background-color: #262626"
                  title="Пометить как брак"
                  @click="makeWaste(item)"
              >
                <b>Б</b>
              </button>
              <button
                  v-if="item.waste_qty+item.back_qty < item.quantity"
                  style="background-color: #c69500"
                  title="Пометить как возврат"
                  @click="moneyBack(item)"
              >
                <b>В</b>
              </button>
              <button
                  v-if="item.waste_qty+item.back_qty < item.quantity"
                  title="Заявка"
                  @click="makeRequest(item)"
                  style="background-color: steelblue"
              >
                <b>З</b>
              </button>
            </td>
            <td>{{ item.product.group_name }}</td>
            <td>
              {{ item.name }}
            </td>
            <td>
              <span v-if="item.product.type === 'G'">Продажа</span>
              <span v-if="item.product.type === 'S' ">Услуги</span>
            </td>
            <td style="width: auto; white-space: nowrap; text-align: center !important;">
              <span v-if="item.payment_type === 'N'">
                Нал
              </span>
              <span v-if="item.payment_type === 'B'">
                Безнал
              </span>
              <span v-if="item.payment_type === 'K'">
                Карточка
              </span>
              <div v-if="item.waste_qty > 0" class="text-danger">Брак: {{ item.waste_qty }}шт</div>
              <div v-if="item.back_qty > 0" class="text-danger">Возврат: {{ item.back_qty }}шт</div>

            </td>
            <td class="text-center">{{ item.quantity }}</td>
            <td class="price">
              <div class="price-with-icon">
                <span class="price-text">{{ item.price.toFixed(2) }}</span>
                <template v-if="item.price_type === 'D'">
                  <img src="/static/images/discont_icon.jpg" class="price-icon" style="opacity: 0.5">
                </template>
                <template v-if="item.price_type === 'D2'">
                  <img src="/static/images/discont_icon2.jpg" class="price-icon" style="opacity: 0.5">
                </template>
              </div>
            </td>
            <td class="text-center">{{ item.total.toFixed(2) }}</td>
            <td class="text-center" style="font-weight: bold">{{ item.worker_sub_total }}</td>
            <td>{{ item.user.username }}</td>
            <td :title="formatDate(item.ts)">{{ formatDate(item.ts).split(' ')[1] }}</td>
          </tr>
          </tbody>
          <tbody v-if="report">
          <tr>
            <th colspan="5" class="text-right">Всего услуг</th>
            <td>{{ report.serviceTotal.toFixed(2) }}</td>
            <th colspan="2" class="text-right">Итого</th>
            <th colspan="" class="">{{ (report.total1 + report.total2).toFixed(2) }}</th>

            <td colspan="" style="font-weight: bold">{{ report.workerTotal.toFixed(2) }}</td>
            <td colspan="2"></td>
          </tr>
          <tr>
            <th colspan="5" class="text-right">Всего продаж</th>
            <td>{{ report.goodsTotal.toFixed(2) }}</td>
            <th colspan="2" class="text-right">Итого нал</th>
            <td colspan="2" class="">{{ (report.cacheTotal1 + report.cacheTotal2).toFixed(2) }}</td>
            <td colspan=""></td>
            <td colspan="3"></td>
          </tr>
          <tr>

            <th colspan="8" class="text-right">Итого карта</th>
            <td colspan="2" class="">{{ (report.cardTotal1 + report.cardTotal2).toFixed(2) }}</td>
            <td colspan=""></td>
            <td colspan=""></td>
          </tr>
          <tr>
            <th colspan="8" class="text-right">Итого безнал</th>
            <td colspan="2" class="">{{ (report.bankTotal1 + report.bankTotal2).toFixed(2) }}</td>
            <td colspan=""></td>
            <td colspan=""></td>
          </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>

</template>

<script>
const categories = JSON.parse(document.getElementById('key-types').innerText)
let _categories = []
categories.forEach(function (c) {
  if (!c.is_internal) {
    _categories.push(c)
  }
})
// const products = JSON.parse(document.getElementById('AllProducts').innerText)
const productX = {}
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
const moment = require('moment');
import Autocomplete from '@trevoreyre/autocomplete-vue'
import '@trevoreyre/autocomplete-vue/dist/style.css'
import VueBootstrapAutocomplete from '@vue-bootstrap-components/vue-bootstrap-autocomplete';
import {debounce} from 'lodash';
import NProgress from 'nprogress';
import 'nprogress/nprogress.css';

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
  components: {VueBootstrapAutocomplete, Autocomplete},
  data() {
    return {
      acceptQuantity: 1,
      staticRoot: '',
      categories: _categories,
      currentCategory: null,
      categoryProducts: [],
      productX: {},
      sort: {
        by: 'ts',
        dir: -1,
      },
      order: {
        paymentType: 'N',
        priceType: priceTypes[0].value,
        client: null,
        item: null,
        quantity: 1
      },
      orders: {},
      priceTypes: priceTypes,
      showSelect: false,
      dateFrom: moment().format('YYYY-MM-DD'),
      dateTo: moment().format('YYYY-MM-DD'),
      report: null,
      selected: true,
      options: [
        {text: 'Заказ', value: true},
        {text: 'Отчет', value: false}
      ],
      searchedProducts: [],
      productsQuery: null,
      selectedProduct: null,
      currentQty: 1,
      today: moment().format('YYYY-MM-DD'),
      sortBy: 'ts',
      sortDir: 1,
    }
  },
  computed: {
    acceptConfirmData() {
      if (!this.order.item) return null;

      const currentQty = this.order.item.shop_stock || 0;
      const newQty = currentQty + parseInt(this.acceptQuantity || 0);

      return {
        currentQty,
        newQty,
        acceptQty: this.acceptQuantity
      };
    }
  },
  mounted() {
    NProgress.start();
    this.productsX = productX
    this.getReport()
    NProgress.done();

  },
  methods: {
    updateProductsData() {
      if (this.currentCategory) {
        this.setCategory(this.currentCategory) // Перезагружаем продукты текущей категории
      }
      if (this.productsQuery) {
        this.searchProduct() // Перезагружаем результаты поиска
      }
    },

    compareObjects(a, b) {
      let dir = this.sortDir
      if (this.sortBy !== 'ts') {
        if (dir > 0) {
          return a.product[this.sortBy] > b.product[this.sortBy] ? -1 : 1
        } else {
          return a.product[this.sortBy] < b.product[this.sortBy] ? -1 : 1
        }
      } else {
        if (dir > 0) {
          return a.ts > b.ts ? -1 : 1
        } else {
          return a.ts > b.ts ? 1 : -1
        }
      }

    },
    setSort(key) {
      if (this.sortBy === key) {
        this.sortDir = -this.sortDir
      } else {
        this.sortBy = key
        this.sortDir = 1
      }
      this.report.orders.sort(this.compareObjects)
    },
    setCategory: function (category) {
      NProgress.start();
      this.currentCategory = category;
      let self = this;
      axios.get(`/api/category/${self.currentCategory.id}/products/?shopOnly=true`)
          .then(function (resp) {
            console.log(resp)
            self.categoryProducts = resp.data;
            NProgress.done();
          })
          .catch(function (err) {
            console.log(err)
          })
    },
    formatDate(value) {
      return moment(value).format('DD.MM.YYYY kk:mm:ss')
    },
    is_today(value) {
      let now = moment().format('YYYY-MM-DD')
      if (moment(value).format('YYYY-MM-DD') !== now) {
        return false
      }
      return true

    },
    addItem: function (item) {
      this.selectedProduct = item
      this.productsQuery = item.sku
      this.order.item = item
      this.searchedProducts = []

      // Если у продукта нет скидки, устанавливаем стандартную цену
      if (!item.is_discounted) {
        this.order.priceType = 'S'
      }
    },
    removeItem: (idx) => {
      this.order.items.splice(idx, 1);
    },
    deleteOrder: function (item) {
      let self = this
      if (confirm('Удалить запись?')) {
        axios.delete(`/api/order/${item.id}/`).then(function () {
          self.$awn.success('Заявка удалена')
          self.getReport()
          self.updateProductsData();
        }).catch(function (err) {
          console.log(err)
        })
      }
    },
    moneyBack(item) {
      let self = this
      let qty = prompt('Введите количество для возврата:', 1)
      if (qty === null) return
      axios.put(`/api/order/${item.id}/`, {back: qty}).then(function () {
        self.$awn.success('Возврат проведен, не забудьте сдать заготовку.')
        self.getReport()
        self.updateProductsData()
      }).catch(function (error) {
        self.$awn.warning(error.response.data.message);
      });
    },

    makeWaste(item) {
      let self = this
      let qty = prompt('Введите количество для брака:', 1)
      if (qty === null) return
      axios.put(`/api/order/${item.id}/`, {waste: qty}).then(function () {
        self.$awn.success('Брак проведен, не забудьте сдать заготовку.')
        self.getReport()
        self.updateProductsData()
      }).catch(function (error) {
        self.$awn.warning(error.response.data.message);
      });
    },

    makeRequest(item) {
      const self = this;
      const qty = prompt('Введите количество для заявки:');
      if (qty === null) return;

      axios.put(`/api/order/${item.id}/`, {request: qty})
          .then(() => {
            if (self.$awn?.success) self.$awn.success('Заявка принята.');
            else alert('Заявка принята.'); // fallback
            self.getReport();
          })
          .catch(function (error) {
            self.$awn.warning(error.response.data.message);
          });
    },


    acceptOrder: function () {
      if (!this.order.item?.id) {
        this.$awn.warning('Выберите продукт для приходования');
        return;
      }

      if (!this.acceptQuantity || this.acceptQuantity < 1) {
        this.$awn.warning('Укажите корректное количество');
        return;
      }

      const data = this.acceptConfirmData;
      const confirmMessage = `
    <div style="font-size: 16px; line-height: 1.5;">
      <p>Вы уверены, что хотите добавить продукцию?</p>
      <p>Текущее кол-во: <b>${data.currentQty}</b></p>
      <p>Добавляемое кол-во: <b>${data.acceptQty}</b></p>
      <p>Итоговое кол-во: <b>${data.newQty}</b></p>
    </div>
  `;

      const confirmOptions = {
        labels: {
          confirm: 'Подтвердите действие',
          cancel: 'Отмена'
        },
        modalClass: 'custom-confirm-modal'
      };

      this.$awn.confirm(
          confirmMessage,
          async () => {
            try {
              await axios.post('/api/products-accept/', [{id: this.order.item.id, qty: this.acceptQuantity}]);
              this.$awn.success('Продукция добавлена в мастерскую');
              this.acceptQuantity = 1;

              // Принудительно обновляем данные о товаре
              const response = await axios.get(`/api/product/${this.order.item.id}/`);
              this.order.item = response.data;
              this.updateProductsData();
            } catch (err) {
              this.$awn.alert(err.response?.data || 'Ошибка при сохранении');
            }
          },
          () => {
          },
          confirmOptions
      );
    },
    saveOrder: async function () {
      NProgress.start();
      let self = this;

      // Проверки как в acceptOrder
      if (!this.order.item || !this.order.item.id) {
        this.$awn.warning('Выберите продукт для добавления');
        NProgress.done();
        return;
      }

      if (!this.order.quantity || this.order.quantity < 1) {
        this.$awn.warning('Укажите корректное количество');
        NProgress.done();
        return;
      }

      if (self.order.paymentType === 'B' && self.order.client === null) {
        self.$awn.warning('При выборе безналичной оплаты обязательно заполнение поля "Организация"');
        NProgress.done();
        return;
      }

      try {
        // Получаем актуальные данные о товаре
        const response = await axios.get(`/api/product/${this.order.item.id}/`);
        const currentProductData = response.data;

        // Проверка количества на складе
        const stockQty = currentProductData.shop_stock;
        const requestedQty = this.order.quantity;

        if (stockQty <= 0) {
          this.$awn.warning('Сделайте приход товара перед добавлением');
          NProgress.done();
          return;
        }

        if (requestedQty > stockQty) {
          const neededQty = requestedQty - stockQty;
          this.$awn.warning(`На складе не хватает товара. Текущее: ${stockQty} шт. Необходимо добавить не менее: ${neededQty} шт.`);
          NProgress.done();
          return;
        }

        // Если проверки пройдены, создаем заказ
        const orderResponse = await axios.post('/api/order/', self.order);
        console.log(orderResponse);
        self.$awn.success(`${self.order.item.sku} добавлен`);

        let paymentType = self.order.paymentType + '';
        let priceType = self.order.priceType + '';

        self.order = {
          paymentType: paymentType,
          client: null,
          item: null,
          priceType: priceType,
          quantity: 1
        };

        self.client = null;
        self.productsQuery = null;
        self.selectedProduct = null;
        self.getReport();
        self.updateProductsData();

      } catch (error) {
        console.error(error.response?.data?.message || error.message);
        self.$awn.error(error.response?.data?.message || 'Произошла ошибка при создании заказа');
      } finally {
        NProgress.done();
      }
    },
    getReport: function () {
      NProgress.start();
      let self = this;
      let dateFrom = moment(self.dateFrom).format('YYYY-MM-DD');
      axios.get(`/api/shop/report/?dateFrom=${dateFrom}&dateTo=${dateFrom}&area=shop`).then(function (resp) {
        console.log(resp.data)
        NProgress.done();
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
      const url = `/api/org-client-search/?q=${encodeURI(input)}&stock=&checkStock=`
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
      this.order.client = result
    },
    delItem(idx) {
      console.log(idx)
      this.order.items.splice(idx, 1);
    },
    onProductSelect(item) {
      console.log(arguments)
      this.selectedProduct = item
      this.order.item = item

      // Если у продукта нет скидки, устанавливаем стандартную цену
      if (!item.is_discounted) {
        this.order.priceType = 'S'
      }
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

    }, 0)
  },
}
</script>

<style>
.sort {
  cursor: pointer;
}

.product-search ul li {
  font-size: 13px;
}

#control-products button {
  display: inline-flex;
  width: 1.3rem;
  height: 1rem;
  justify-content: center;
  align-items: center;
  color: #e5e5e5;
  border: 0;
  border-radius: 5px;
  margin-left: 2px;
}

#control-products button:hover {
  color: white;
  transform: scale(1.16);
}

.table td, .table th {
  padding-right: 10px;
}

.price-type-label {
  font-weight: 350;
  font-size: 11px;
  display: block;
  text-align: center;
  margin-bottom: 6px;
  line-height: 0.5;
}

.custom-confirm-modal {
  font-size: 16px !important;
}

.custom-confirm-modal .awn-popup-body {
  font-size: 16px !important;
  line-height: 1.5 !important;
}

.custom-confirm-modal .awn-buttons .awn-btn {
  font-size: 14px !important;
  padding: 8px 16px !important;
  margin: 0 10px !important;
}

.price-d {
  padding-right: 18px; /* Место для иконки */
  position: relative;
  margin-left: 10px;
}
</style>
