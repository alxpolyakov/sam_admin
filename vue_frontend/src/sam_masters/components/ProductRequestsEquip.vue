<template>
  <!-- Комплектация склад/поставщик-->
  <div class="container">
    <div class="row">
      <div class="row align-items-center ml-2 mb-2">
        <!-- Поля дат и кнопка OK -->
        <div class="col ">
          <div class="input-group input-group-sm">
            <div class="input-group-prepend">
              <span class="input-group-text">Даты</span>
            </div>
            <input type="date" class="form-control form-control-sm" v-model="dateFrom">
            <input type="date" class="form-control form-control-sm" v-model="dateTo">
            <div class="input-group-append">
              <button class="btn btn-primary btn-sm px-2" @click="initData()">OK</button>
            </div>
          </div>
        </div>

        <!-- Кнопка Excel -->
        <div class="col-auto pl-2">
          <a class="btn btn-secondary btn-z"
             title="Скачать Excel"
             style="background: green"
             :href="downloadURL">
            <i class="fa fa-file-excel"></i> Excel
          </a>
        </div>

        <!-- Кнопка Отправить по емейл -->
        <div class="col-auto pl-2" v-if="fromSupplier">
          <a class="btn btn-secondary btn-z"
             title="Отправить заявку"
             style="background: blue"
             @click="sendMail()">
            <i class="fa fa-envelope"></i> Отправить заявку
          </a>
        </div>

      </div>
    </div>
    <div class="row">
      <div class="accordion col-12 d-inline-block" id="accordionExample">
        <div class="card" v-for="(doc, idx) in documents" :key="doc.id"
        >
          <div class="card-header" data-toggle="collapse"
               :data-target="'#collapse-'+doc.id"
               :aria-expanded="(idx==0)?true:false"
          >
            <h6 class="title">
              {{ doc.id }},&nbsp;№ {{ doc.shop.sort }}, {{ doc.shop.name }} ({{ doc.shop.phone }})

              <!-- Бейдж статуса -->

              <span v-if="doc.is_equipped && fromSupplier === false"
                    class="status-badge badge-equiped">
                <i class="fas fa-truck"></i> Отгружено
              </span>
              <span v-if="doc.accepted_at !== null"
                    class="status-badge badge-accepted">
                <i class="fas fa-check-circle"></i> Приходовано
              </span>
              <span v-if="doc.accepted_at === null && !doc.is_equipped"
                    class="status-badge badge-new">
                <i class="fas fa-clock"></i> Необработанная
              </span>

            </h6>
          </div>
          <div :id="'collapse-'+doc.id" class="collapse"
               :class="(idx==0)?'show':''"
               data-parent="#accordionExample">
            <div class="card-body d-flex ">
              <div class="p-2">
                <div class="row mb-1">
                  <div class="col-7" v-if="doc.supplier_orders.length!==0">
                    <div v-for="o in doc.supplier_orders" :key="o.id"
                         v-text="`Заявка №${o.id} от ${formatDate(o.ts)} поставщик ${o.supplier.name}`"></div>
                  </div>
                  <div class="button-group mb-2">
                    <button @click="sendToShop(doc)"
                            v-if="fromSupplier === false"
                            :disabled="doc.is_equipped"
                            class="btn btn-sm btn-info">
                      Отгрузить
                    </button>
                    <button @click="updateQty(doc)"
                            class="btn btn-sm btn-success ml-2">
                      Сохранить изменения
                    </button>
                    <button class="btn btn-sm btn-warning ml-2"
                            data-toggle="modal"
                            :data-target="'#add-item-modal-'+doc.id">
                      <i class="fa-solid fa-plus"></i> Добавить продукт
                    </button>
                  </div>
                </div>

                <!-- Модальное окно для добавления продукта -->
                <div class="modal fade" :id="'add-item-modal-'+doc.id" tabindex="-1" role="dialog"
                     :aria-labelledby="'add-item-modal-lbl-'+doc.id" aria-hidden="true">
                  <div class="modal-dialog modal-lg" role="document">
                    <div class="modal-content">
                      <div class="modal-header">
                        <h5 class="modal-title" :id="'#add-item-modal-lbl-'+doc.id"
                            v-text="'Добавить продукт в запрос №'+doc.id"></h5>
                        <button type="button" class="close" data-dismiss="modal" aria-label="Close"
                                @click="resetData()">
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
                            <button class="btn btn-primary" @click="addItem(doc.id)">Добавить</button>
                          </div>
                        </div>
                      </div>
                    </div>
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
                    <th></th>
                  </tr>
                  </thead>
                  <tbody v-for="req in doc.product_requests" :key="req.id">
                  <tr v-for="(x, idx) in req.items" :key="x.id">
                    <td>{{ idx + 1 }}</td>
                    <td>{{ x.item.group_name }}</td>
                    <td>{{ x.item.sku }}</td>
                    <td>
                      <div class="form-group form-group-sm mb-0 w-5em">
                        <input type="number" class="form-control form-control-xs"
                               step="1" v-model="x.qty">
                      </div>
                    </td>
                    <td>{{ x.user_name }}</td>
                    <td>
                      <div class="form-group form-group-sm mb-0">
                        <input type="text" v-model="x.comment" class="form-control form-control-xs">
                      </div>
                    </td>
                    <td>
                      <button class="btn btn-sm btn-success" title="Обновить количество" @click="updateQty(doc)">
                        <i class="fa fa-save"></i>
                      </button>
                      &nbsp;
                      <button class="btn btn-danger btn-sm" @click="confirmDelete(x)">
                        <i class="fa-solid fa-trash"></i>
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
  </div>
</template>

<script>
import {debounce} from "lodash";
import VueBootstrapAutocomplete from "@vue-bootstrap-components/vue-bootstrap-autocomplete";
import NProgress from 'nprogress';
import 'nprogress/nprogress.css';

const moment = require('moment');

const categories = JSON.parse(document.getElementById('key-types').innerText)
// const products = JSON.parse(document.getElementById('AllProducts').innerText)
// const productX = {}
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';

const currentDate = new Date();
const currentDay = currentDate.getDay();
const offsetToLastSunday = (currentDay + 7) % 7;
const lastSundayDate = new Date(currentDate);
lastSundayDate.setDate(currentDate.getDate() - offsetToLastSunday);


export default {
  name: 'ProductRequestsEquip',
  components: {VueBootstrapAutocomplete},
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
      dateFrom: moment(lastSundayDate).format('YYYY-MM-DD'),
      dateTo: moment().format('YYYY-MM-DD'),
      sourceURL: null,
      orderedDocs: [],
      fromSupplier: null,
      downloadURL: null,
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
    initData() {

      let self = this;
      if (self.from_supplier === 'false') {
        self.fromSupplier = false
      } else {
        self.fromSupplier = true
      }
      let url
      // self.dateFrom = new Date().getDate()
      let dateFrom = moment(self.dateFrom).format('YYYY-MM-DD')
      let dateTo = moment(self.dateTo).format('YYYY-MM-DD')
      if (self.newOnly) {
        if (!self.toStorage) {
          url = '/api/storage-admin/unprocessed/'
        }
      } else {
        if (self.fromSupplier) {
          url = `/api/storage-admin/from-supplier/?dateFrom=${dateFrom}&dateTo=${dateTo}`
          self.downloadURL = `/api/storage-admin/supplier-requests/?dateFrom=${dateFrom}&dateTo=${dateTo}&excel=1`
        } else {
          url = `/api/storage-admin/from-storage/?dateFrom=${dateFrom}&dateTo=${dateTo}`
          self.downloadURL = `/api/storage-admin/storage-requests/?dateFrom=${dateFrom}&dateTo=${dateTo}&excel=1`
        }

      }
      NProgress.start()
      axios.get(url).then(function (resp) {
        self.orderedDocs = resp.data.documents
        resp.data.forEach(function (doc) {
          doc.product_requests.forEach(function (r) {
            r.items.forEach(function (item) {
              item.accepted_qty = 0
            })
          })
        })
        NProgress.done()
        self.documents = resp.data
      }).catch(function (err) {
        console.log(err)
      })
    },
    updateQty(doc) {
      let self = this
      let data = {request: doc.id, items: []}
      doc.product_requests.forEach(function (req) {
        req.items.forEach(function (item) {
          data.items.push({id: item.id, qty: item.qty, comment: item.comment})
        })
      })
      axios.put('/api/product-requests-list/', data).then(function () {
        self.$awn.success('Изменения внесены')
      }).catch(function (err) {
        self.$awn.warning(err.response.data.message)
      })
      self.initData()
    },

    searchProduct: debounce(function () {
      let self = this
      if (!self.productsQuery) {
        self.searchedProducts = []
        return
      }

      // Определяем значение area в зависимости от fromSupplier
      const areaParam = self.fromSupplier ? 'suppliers' : 'storage'
      const url = `/api/product-search/?q=${encodeURI(self.productsQuery)}&area=${areaParam}`

      axios.get(url)
          .then(function (resp) {
            self.searchedProducts = resp.data
          })
          .catch(function (err) {
            console.log(err)
          })
    }, 0),
    onProductSelect(evt) {
      this.selectedProduct = evt
    },
    confirmDelete(item) {
      const productInfo = `Группа: ${item.item.group_name}, Артикул: ${item.item.sku}, Количество: ${item.qty}`
      this.$awn.confirm(
          `Вы уверены, что хотите удалить этот элемент?<br><br>${productInfo}`,
          () => this.delItem(item.id),
          () => {
          }
      )
    },
    delItem(requestItemId) {
      let self = this
      let url = `/api/storage-admin/processed/${requestItemId}`
      axios.delete(url).then(function (resp) {
        self.$awn.success(resp.data.message)
        self.initData() // Обновляем данные после удаления
      }).catch(function (err) {
        self.$awn.warning(err.response.data.message)
      })
    },
    sendToShop(doc) {
      let self = this;

      // Фильтруем только stock_only позиции
      const stockOnlyItems = [];
      doc.product_requests.forEach(req => {
        req.items.forEach(item => {
          if (item.item.stock_only) {
            stockOnlyItems.push(item);
          }
        });
      });

      // Если нет stock_only позиций
      if (stockOnlyItems.length === 0) {
        this.$awn.warning('Складские позиции отсутствуют в заявке');
        return;
      }

      // Подготовка данных для подтверждения
      let totalItems = stockOnlyItems.length;
      let totalQty = 0;
      let itemsSummary = [];

      // Собираем информацию о позициях
      stockOnlyItems.forEach(item => {
        totalQty += item.qty || 0;
        itemsSummary.push({
          name: item.item.group_name + ' ' + item.item.sku,
          qty: item.qty
        });
      });

      // Формируем HTML для отображения списка товаров
      let itemsList = itemsSummary.map(item =>
          `<li>${item.name} - ${item.qty} шт.</li>`
      ).join('');

      const confirmMessage = `
    <div style="font-size: 16px; line-height: 1.4;">
      <p>Вы уверены, что хотите отгрузить складские позиции заявки №${doc.id}?</p>
      <p>Мастерская: <b>${doc.shop.name}</b></p>
      <p>Количество складских позиций: <b>${totalItems}</b></p>
      <p>Общее количество товаров: <b>${totalQty}</b></p>
      ${totalItems <= 10 ? `<ul style="max-height: 200px;font-size: 13px; overflow-y: auto;">${itemsList}</ul>` : ''}
    </div>
  `;

      const confirmOptions = {
        labels: {
          confirm: 'Отгрузить',
          cancel: 'Отмена'
        },
        modalClass: 'custom-confirm-modal'
      };

      this.$awn.confirm(confirmMessage, () => {
        axios.post('/api/storage-admin/unprocessed/', doc).then(function (resp) {
          self.initData();
          self.$awn.success(resp.data.message);
        }).catch(function (err) {
          self.$awn.warning(err.response.data.message);
          console.log(err);
        });
      }, () => {
        console.log('Отгрузка отменена пользователем');
      }, confirmOptions);
    },


    sendMail() {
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
        if (resp.data.result) {
          self.initData()
        }
      }).catch(function (err) {
        console.log(err);
        alert('Заполните все значения')
      })

    },
    addItem(docID) {
      let self = this
      if (this.qty === 0) {
        self.$awn.warning('Введите положительное число')
        return
      }
      if (this.selectedProduct === null) {
        self.$awn.warning('Укажите продукт')
        return
      }
      let isErr;
      let data = {
        productID: self.selectedProduct.id,
        qty: self.qty,
        comment: self.comment,
      }
      axios.post(`/api/product-request/${docID}/add-item/`, data).then(function (resp) {
        if (!resp.data.success) {
          isErr = true
          return
        }
        self.$awn.success('Продукт добавлен')
        self.initData()
      }).catch(function (err) {
        console.log(err)
        isErr = true
        self.$awn.warning(err.response.data.message)
      })
      if (isErr) {
        return;
      }
      this.resetData()
    },
    resetData() {
      this.qty = null;
      this.searchedProducts = [];
      this.selectedProduct = null;
      this.comment = null;

      const modalBackdrop = document.querySelector(".modal-backdrop");
      if (modalBackdrop) modalBackdrop.style.display = "none";

      const modal = document.querySelector('.modal.fade.show');
      if (modal) {
        modal.style.display = "none";
        modal.classList.remove("show");
      }
    },
    formatDate(value) {
      return moment(value).format('DD.MM.YYYY kk:mm:ss')
    },

  },
  computed: {},

}
</script>

<style>
.width-auto {
  width: auto !important;
}

tr.item-store td {
  background: darkseagreen;
}
</style>
