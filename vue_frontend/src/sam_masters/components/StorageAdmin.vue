<template>
  <!-- Нераспределенные заявки/Отгруженные заявки со склада -->
  <div class="container">
    <div class="row" v-if="!newOnly">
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
              <button class="btn btn-primary btn-sm px-2" @click="initData()"><i class="fa-solid fa-arrows-rotate"></i>
              </button>
            </div>
          </div>
        </div>

        <!-- Кнопка Excel -->
        <div class="col-auto pl-2">
          <a class="btn btn-secondary btn-z" title="Скачать Excel" style="background: green"
             :href="`/api/storage-admin/processed/?dateFrom=${dateFrom}&dateTo=${dateTo}&excel=true`">
            <i class="fa fa-file-excel"></i> Excel
          </a>
        </div>
      </div>
    </div>
    <div class="row">
      <div class="accordion col-12" id="accordionExample">
        <div class="card" v-for="(doc, idx) in documents" :key="doc.id">
          <div class="card-header" data-toggle="collapse"
               :data-target="'#collapse-'+doc.id"
               :aria-expanded="(idx==0)?true:false">
            <h6 class="title">
              {{ doc.id }},&nbsp;№ {{ doc.shop.sort }}, {{ doc.shop.name }} ({{ doc.shop.phone }})

              <!-- Бейдж статуса -->
              <span v-if="doc.is_equipped" class="status-badge badge-equiped">
                <i class="fas fa-truck"></i> Отгружено
              </span>
              <span v-if="doc.accepted_at !== null" class="status-badge badge-accepted">
                <i class="fas fa-check-circle"></i> Приходовано
              </span>
              <span v-if="doc.accepted_at === null && !doc.is_equipped" class="status-badge badge-new">
                <i class="fas fa-clock"></i> Новая
              </span>
            </h6>
          </div>

          <div :id="'collapse-'+doc.id" class="collapse"
               :class="(idx==0)?'show':''"
               data-parent="#accordionExample">
            <div class="card-body">
              <div class="button-group mb-2">
                <button v-if="newOnly"
                        @click="sendToShop(doc)"
                        class="btn btn-sm btn-info"
                        :disabled="doc.is_equipped">
                  Отгрузить
                </button>
                <button v-if="newOnly"
                        @click="updateQty(doc)"
                        class="btn btn-sm btn-success ml-2">
                  Сохранить изменения
                </button>
                <button v-if="newOnly"
                        class="btn btn-sm btn-warning ml-2"
                        data-toggle="modal"
                        :data-target="'#add-item-modal-'+doc.id">
                  <i class="fa-solid fa-plus"></i> Добавить продукт
                </button>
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
              <table class="table table-sm table-condensed table-responsive">
                <thead>
                <tr>
                  <th>№</th>
                  <th>Группа</th>
                  <th>Артикул</th>
                  <th>Количество</th>
                  <th>Мастер</th>
                  <th>Телефон</th>
                  <th>Примечание</th>
                  <th>Операции</th>
                </tr>
                </thead>
                <tbody v-for="req in doc.product_requests" :key="req.id">
                <tr v-for="(x, idx) in req.items" :key="x.id" :class="{'stock-only-row': x.item.stock_only}">
                  <td>{{ idx + 1 }}</td>
                  <td>{{ x.item.group_name }}</td>
                  <td>{{ x.item.sku }}</td>
                  <td>
                    <div class="form-group form-group-sm mb-0 w-5em">
                      <input type="number" class="form-control form-control-sm"
                             step="1" v-model="x.qty">
                    </div>
                  </td>
                  <td class="text-truncate" style="max-width: 70px" v-bind:title="x.user_name">{{ x.user_name }}</td>

                  <td>{{ x.user.phone }}</td>

                  <td>
                    <div class="form-group form-group-sm mb-0" v-if="doc">
                      <input type="text" v-model="x.comment" class="form-control form-control-xs"
                             style="max-width: 80px">
                    </div>
                  </td>
                  <td>
                    <button class="btn btn-danger btn-sm" @click="confirmDelete(x)">
                      <i class="fa-solid fa-trash"></i>
                    </button>
                    &nbsp;
                    <button class="btn btn-sm btn-success" @click="updateQty(doc)">
                      <i class="far fa-save"></i>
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
import NProgress from 'nprogress';
import 'nprogress/nprogress.css';

const moment = require('moment');

const categories = JSON.parse(document.getElementById('key-types').innerText)
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
let dateFrom = moment().format('YYYY-MM') + '-01'

export default {
  name: 'StorageAdmin',
  components: {VueBootstrapAutocomplete},
  props: {
    newOnly: null,
    toStorage: null
  },

  data() {
    return {
      staticRoot: '',
      categories: categories,
      documents: [],
      dateFrom: dateFrom,
      dateTo: moment().format('YYYY-MM-DD'),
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
  },
  methods: {
    initData() {
      let self = this;
      let url
      let dateFrom = moment(self.dateFrom).format('YYYY-MM-DD')
      let dateTo = moment(self.dateTo).format('YYYY-MM-DD')
      if (self.newOnly) {
        if (!self.toStorage) {
          url = '/api/storage-admin/unprocessed/'
        }
      } else {
        if (!self.toStorage) {
          url = `/api/storage-admin/processed/?dateFrom=${dateFrom}&dateTo=${dateTo}`
        }
      }
      NProgress.start()
      axios.get(url).then(function (resp) {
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

    searchProduct: debounce(function () {
      let self = this
      if (!self.productsQuery) {
        self.searchedProducts = []
      }
      const url = `/api/product-search/?q=${encodeURI(self.productsQuery)}&area=unprocessed`
      axios.get(url).then(function (resp) {
        self.searchedProducts = resp.data
      }).catch(function (err) {
        console.log(err);
      })
    }, 0),
    onProductSelect(evt) {
      this.selectedProduct = evt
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

.btn.btn-sm.btn-info .fa.fa-save {
  padding: 0 0.1rem;
}

/* Стиль для товаров с stock_only: true */
.stock-only-row {
  background-color: #fff3cd !important; /* Желтый фон */
}

.table input {
  height: 22px;
}

.table {
  width: max-content;
}

.accordion {
  width: 100%;
  max-width: 1200px;
  min-width: 1200px;
}
</style>