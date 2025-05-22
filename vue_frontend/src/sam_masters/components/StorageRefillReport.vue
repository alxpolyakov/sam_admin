<template>
  <div class="">
    <div class="row" v-if="!newOnly">

      <!--Даты-->
      <div class="col-3 input-group input-group-sm date-range-container">
        <div class="input-group-prepend">
          <span class="input-group-text">Даты</span>
        </div>
        <input type="date" class="form-control form-control-sm" v-model="dateFrom">
        <input type="date" class="form-control form-control-sm" v-model="dateTo">
        <div class="input-group-append">
          <button class="btn btn-primary btn-sm px-2" @click="initData()" title="Обновить">
            <i class="fas fa-sync-alt"></i>
          </button>
        </div>
      </div>

      <!--Сортировка-->
      <div class="col-3 input-group input-group-sm date-range-container">
        <div class="input-group-prepend">
          <span class="input-group-text">Сортировка</span>
        </div>
        <select class="form-control form-control-sm"
                v-model="selectedSort"
                @change="sortOrders">
          <option v-for="option in sortOptions"
                  :value="option.value"
                  :key="option.value">{{ option.label }}
          </option>
        </select>
      </div>

      <!--Поиск-->
      <div class="col-3 input-group input-group-sm date-range-container">
        <div class="input-group-prepend">
          <div class="input-group input-group-sm">
            <input
                type="number"
                class="form-control"
                placeholder="Номер заявки"
                v-model.number="searchOrderId"
                @keyup.enter="loadSpecificOrder"
                min="1"
            >
            <div class="input-group-append">
              <button
                  class="btn btn-primary btn-sm px-2"
                  @click="loadSpecificOrder"
                  :disabled="!searchOrderId">
                <i class="fas fa-search"></i>
              </button>
            </div>
            <div class="input-group-append">
              <button
                  class="btn btn-danger btn-sm px-2"
                  @click="initData"
                  v-if="isSpecificOrderSearch"
                  title="Вернуться ко всем заявкам">
                <i class="fas fa-times"></i> Сбросить
              </button>
            </div>
          </div>

        </div>
      </div>


    </div>

    <div class="row mt-3">
      <div class="col-5">
        <div v-if="orders.length === 0" class="alert alert-info">
          Нет данных для отображения
        </div>

        <div class="accordion" id="ordersAccordion" v-else>
          <div class="card" v-for="(order, index) in orders" :key="order.id">
            <div class="card-header" :id="'heading' + index" data-toggle="collapse"
                 :data-target="'#collapse' + index" :aria-expanded="index === 0">
              <h6 class="title mb-0">
                Заявка #{{ order.id }} - {{ order.supplier_name || 'Без поставщика' }}
                ({{ formatDate(order.ts) }})

                <span v-if="order.is_received" class="status-badge badge-accepted ml-2">
                  <i class="fas fa-check-circle"></i> Приходована
                </span>

                <span v-if="order.confirmed && !order.is_received" class="status-badge badge-danger ml-2">
                  <i class="fas fa-lock"></i> Утверждена
                </span>

                <span v-if="!order.confirmed && !order.is_received" class="status-badge badge-new ml-2">
                  <i class="fas fa-clock"></i> Необработанная
                </span>

              </h6>
            </div>

            <div :id="'collapse' + index" class="collapse" :class="{show: index === 0}"
                 :aria-labelledby="'heading' + index" data-parent="#ordersAccordion">
              <div class="card-body p-2">
                <div class="d-flex mb-2 mt-4 ml-2">

                  <button class="btn btn-primary btn-sm ml-3" @click="saveOrder(order)"
                          v-if="!order.confirmed && Array.isArray(order.items) && order.items.length">
                    <i class="fa fa-save"></i> Сохранить изменения
                  </button>

                  <button class="btn btn-warning btn-sm ml-3"
                          data-toggle="modal"
                          :data-target="'#addItemModal-' + order.id"
                          v-if="!order.confirmed">
                    <i class="fa-solid fa-plus"></i> Добавить товар
                  </button>

                  <!-- Кнопка Excel -->
                  <a
                      class="btn btn-success btn-sm ml-3"
                      title="Скачать Excel"
                      :href="`/api/supplier-orders/${order.id}/download/`"
                      :download="`order-${order.id}.xlsx`"
                      v-if="Array.isArray(order.items) && order.items.length">

                    <i class="fa fa-file-excel"></i> Excel
                  </a>

                  <button class="btn btn-danger btn-sm ml-3" @click="confirmOrder(order)"
                          v-if="!order.confirmed && hasValidItems(order)">
                    <i class="fas fa-check-circle"></i> Подтвердить
                  </button>


                  <button class="btn btn-success btn-sm ml-3" @click="sendEmail(order)"
                          v-if="order.confirmed && !order.is_received">
                    <i class="fas fa-envelope"></i> Отправить
                  </button>

                  <button class="btn btn-danger btn-sm ml-3" @click="receiveOrder(order)"
                          v-if="order.confirmed && !order.is_received">
                    <i class="fas fa-check-circle"></i> Приходовать
                  </button>

                  <div v-if="order.accept && order.accept.accepted_by"
                       class="align-items-center bg-light-success rounded-pill ml-3"
                       style="font-size: 0.8rem; font-weight: 400; color: lightslategray">
                    <i class="fas fa-check-circle mr-2" style="color: #2e6da4"></i>
                    <span>Приход {{ formatDate(order.accept.ts) }} | {{ order.accept.accepted_by }}</span>
                  </div>
                </div>

                <!-- Модальное окно для добавления товара -->
                <div class="modal fade" :id="'addItemModal-' + order.id" tabindex="-1" role="dialog"
                     :aria-labelledby="'addItemModalLabel-' + order.id" aria-hidden="true">
                  <div class="modal-dialog modal-lg" role="document">
                    <div class="modal-content">
                      <div class="modal-header">
                        <h5 class="modal-title" :id="'addItemModalLabel-' + order.id">
                          Добавить товар в заявку #{{ order.id }}
                        </h5>
                        <button type="button" class="close" data-dismiss="modal" aria-label="Close"
                                @click="resetAddItemData()">
                          <span aria-hidden="true">&times;</span>
                        </button>
                      </div>
                      <div class="modal-body text-left">
                        <div class="row">
                          <div class="col-8">
                            <label>Поиск товара</label>
                            <vue-bootstrap-autocomplete
                                :ref="'productSearch' + order.id"
                                v-model="productQuery"
                                :data="searchedProducts"
                                :serializer="function (item) {return `${item.sku}`}"
                                :maxMatches="999"
                                @hit="onProductSelect"
                                placeholder="Введите артикул или название"
                                @input="searchProducts">
                              <template slot="suggestion" slot-scope="{ data, htmlText }">
                                <div>
                                  <span v-html="htmlText"></span>
                                  <small class="ml-2 text-muted">{{ data.group_name }}</small>
                                </div>
                              </template>
                            </vue-bootstrap-autocomplete>
                          </div>
                          <div class="col-2">
                            <label>Кол-во</label>
                            <input type="number" class="form-control" v-model.number="newItemQty" min="1" step="1">
                          </div>
                        </div>
                      </div>
                      <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-dismiss="modal"
                                @click="resetAddItemData()">Отмена
                        </button>
                        <button type="button" class="btn btn-primary" @click="addItemToOrder(order)"
                                :disabled="!selectedProduct || !newItemQty">
                          Добавить
                        </button>
                      </div>
                    </div>
                  </div>
                </div>

                <div class="table-responsive ml-4">
                  <table class="table table-sm table-bordered table-condensed width-auto">
                    <thead>
                    <tr>
                      <th>№</th>
                      <th>Группа</th>
                      <th>Артикул</th>
                      <th>Количество</th>
                      <th scope="col">Примечание</th>
                      <th v-if="!order.confirmed">Действия</th>
                    </tr>
                    </thead>
                    <tbody>
                    <tr v-for="(item, idx) in order.items" :key="item.id">
                      <td class="text-nowrap">{{ idx + 1 }}</td>
                      <td class="text-nowrap">{{ item.item.group_name }}</td>
                      <td class="text-nowrap">{{ item.item.sku }}</td>
                      <td class="text-nowrap">
                        <input type="number"
                               class="form-control form-control-sm d-inline-block input-sm input-narrow"
                               style="height: 20px;"
                               v-model="item.qty"
                               :disabled="order.confirmed"
                               min="0">
                      </td>
                      <td class="text-nowrap">

                        <input type="text"
                               class="form-control form-control-sm"
                               style="height: 20px;"
                               v-model="item.note"
                               :disabled="order.confirmed">
                      </td>
                      <td class="text-nowrap" v-if="!order.confirmed">
                        <button class="btn btn-danger btn-sm" @click="removeItem(order, item.id)">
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
  </div>
</template>

<script>
const moment = require('moment');
import NProgress from 'nprogress';
import 'nprogress/nprogress.css';
import VueBootstrapAutocomplete from "@vue-bootstrap-components/vue-bootstrap-autocomplete";
import {debounce} from "lodash";

const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';

export default {
  name: 'StorageRefillReport',
  components: {
    VueBootstrapAutocomplete
  },
  props: {
    newOnly: Boolean,
    toStorage: Boolean
  },
  data() {
    return {
      sortOptions: [
        {value: 'processing', label: 'По статусу обработки'},
        {value: 'id', label: 'По номеру заявки'}
      ],
      selectedSort: 'processing',
      isSpecificOrderSearch: false,
      searchOrderId: null,
      orders: [],
      dateFrom: moment().startOf('month').format('YYYY-MM-DD'),
      dateTo: moment().format('YYYY-MM-DD'),
      loading: false,
      productQuery: '',
      searchedProducts: [],
      selectedProduct: null,
      newItemQty: 1
    }
  },
  mounted() {
    this.initData();
  },
  methods: {
    async loadSpecificOrder() {
      if (!this.searchOrderId) {
        this.$awn.warning('Введите номер заявки');
        return;
      }

      NProgress.start();
      try {
        const response = await axios.get(`/api/supplier-orders/${this.searchOrderId}/`);
        this.orders = [response.data];
        this.isSpecificOrderSearch = true;
        this.$awn.success(`Заявка №${this.searchOrderId} загружена`);
      } catch (error) {
        if (error.response?.status === 404) {
          this.$awn.warning(`Заявка №${this.searchOrderId} не найдена`);
        } else {
          this.$awn.alert('Ошибка при загрузке заявки');
          console.error('Error loading order:', error);
        }
        this.orders = [];
      } finally {
        NProgress.done();
      }
    },
    sortOrders() {
      if (this.selectedSort === 'id') {
        // Сортировка по ID (новые сверху)
        this.orders.sort((a, b) => b.id - a.id);
      } else {
        this.orders.sort((a, b) => {
          // Сначала необработанные (confirmed=false)
          if (a.confirmed !== b.confirmed) return a.confirmed - b.confirmed;
          // Затем неоприходованные (is_received=false)
          if (a.is_received !== b.is_received) return a.is_received - b.is_received;
          // Новые сверху среди одинаковых статусов
          return new Date(b.ts) - new Date(a.ts);
        });
      }
    },
    searchProducts: debounce(function () {
      if (!this.productQuery || this.productQuery.length < 2) {
        this.searchedProducts = [];
        return;
      }

      axios.get(`/api/product-search/?q=${encodeURI(this.productQuery)}&area=storage`)
          .then(response => {
            console.log(response.data)
            this.searchedProducts = response.data;
          })
          .catch(error => {
            console.error('Error searching products:', error);
            this.$awn.alert('Ошибка при поиске товаров');
          });
    }, 300),

    onProductSelect(product) {
      this.selectedProduct = product;
    },

    async addItemToOrder(order) {
      if (!this.selectedProduct || !this.newItemQty || this.newItemQty <= 0) {
        this.$awn.warning('Укажите товар и количество');
        return;
      }

      NProgress.start();
      try {
        const response = await axios.post(`/api/supplier-orders/${order.id}/add-item/`, {
          item_id: this.selectedProduct.id,
          qty: this.newItemQty
        });

        if (response.data) {
          // Всегда закрываем модальное окно
          const modal = document.getElementById(`addItemModal-${order.id}`);
          if (modal) {
            $(modal).modal('hide'); // eslint-disable-line no-undef
          }

          // Всегда сбрасываем данные
          this.resetAddItemData();

          if (!order.items) {
            order.items = [];
          }

          // Добавляем новый товар
          order.items.push(response.data.item);
          this.$awn.success('Товар добавлен в заявку');
        }

      } catch (error) {
        this.$awn.warning(error.response?.data?.message || 'Ошибка при добавлении товара');
      } finally {
        NProgress.done();
      }
    },

    resetAddItemData() {
      this.productQuery = '';
      this.searchedProducts = [];
      this.selectedProduct = null;
      this.newItemQty = 1;
    },

    async initData(cb) {
      this.isSpecificOrderSearch = false;
      this.searchOrderId = null;
      NProgress.start();
      this.loading = true;
      try {
        const params = {
          date_from: this.dateFrom,
          date_to: this.dateTo
        };

        if (this.newOnly) {
          params.new_only = true;
        }

        const response = await axios.get('/api/supplier-orders/', {params});
        this.orders = response.data;
        this.sortOrders();
      } catch (error) {
        console.error('Error loading orders:', error);
        this.$awn.alert('Ошибка при загрузке заявок');
      } finally {
        NProgress.done();
        this.loading = false;
        if (cb && typeof cb === 'function') {  // Добавляем проверку
          cb();
        }
      }
    },

    hasValidItems(order) {
      return order.items.some(item => item.qty > 0);
    },

    async removeItem(order, itemId) {
      NProgress.start();
      try {
        await axios.delete(`/api/supplier-orders/${order.id}/delete-item/${itemId}/`);
        order.items = order.items.filter(item => item.id !== itemId);
        this.$awn.success('Позиция удалена');
      } catch (error) {
        console.error('Error removing item:', error);
        this.$awn.alert('Ошибка при удалении позиции');
      } finally {
        NProgress.done();
      }
    },

    async saveOrder(order) {
      NProgress.start();
      try {
        const dataToSave = {
          supplier: order.supplier,
          filename: order.filename,
          confirmed: order.confirmed,
          items: order.items
              .filter(item => item.qty > 0)
              .map(item => ({
                id: item.id,
                item_id: item.item.id,
                qty: item.qty,
                note: item.note
              }))
        };

        await axios.put(`/api/supplier-orders/${order.id}/`, dataToSave);
        this.$awn.success('Заявка успешно сохранена');
      } catch (error) {
        console.error('Error saving order:', error.response?.data);
        this.$awn.alert('Ошибка при сохранении заявки: ' +
            (error.response?.data?.error || 'Неизвестная ошибка'));
      } finally {
        NProgress.done();
      }
    },

    async confirmOrder(order) {
      let self = this
      axios.post(`/api/supplier-orders/${order.id}/confirm/`).then(function () {
        self.$awn.success(`Заказ №${order.id} подтвержден`)
        self.initData(NProgress.done)

      }).catch(function (err) {
        self.$awn.alert('Ошибка при приходовании: ' +
            (err.response?.data?.message || err.message))
        self.initData()
      })
    },
    sendEmail(order) {
      let self = this;
      NProgress.start();
      axios.get(`/api/supplier-orders/${order.id}/send-mail/`)
          .then(function (resp) {
            self.initData();  // Убираем колбэк
            self.$awn.success(resp.data.message);
          })
          .catch(function (err) {
            self.initData();  // Убираем колбэк
            self.$awn.alert(err.response.data.message);
            console.log(err);
          })
          .finally(() => NProgress.done());
    },
    receiveOrder(order) {
      NProgress.start();
      let self = this;
      axios.post(`/api/supplier-orders/${order.id}/receive/`)
          .then(function (resp) {
            self.$awn.success(resp.data.message);
            self.initData();  // Убираем колбэк
          })
          .catch(function (err) {
            self.$awn.alert('Ошибка приходования заявки');
            console.log(err);
            self.initData();  // Убираем колбэк
          })
          .finally(() => NProgress.done());
    },

    formatDate(value) {
      return moment(value).format('DD.MM.YYYY HH:mm')
    }
  }
}
</script>

<style>
.width-auto {
  width: auto !important;
}


.accordion {
  width: 100%;
  max-width: 1200px;
  min-width: 900px;
  margin: 0 auto;
}

.accordion .card-header {
  cursor: pointer;
  background-color: #f8f9fa;
  padding: 0.5rem 1rem;
  width: auto;
}

.accordion .card-header .title {
  font-size: 1.0rem;
  font-weight: 500;
  margin-bottom: 0;
}


.btn-sm {
  padding: 0.25rem 0.5rem;
  font-size: 0.875rem;
  line-height: 1.5;
}

.w-auto {
  width: 1%;
  white-space: nowrap;
}

.modal-content {
  padding: 15px;
}

.vue-autocomplete-input {
  width: 100% !important;
}

.vue-autocomplete-list {
  max-height: 300px;
  overflow-y: auto;
}

.vue-autocomplete-list-item {
  padding: 8px 12px;
  cursor: pointer;
}

.vue-autocomplete-list-item:hover {
  background-color: #f8f9fa;
}

#ordersAccordion {
  display: block;
}

.table.table-sm {
  width: auto !important;
}

.input-narrow {
  width: 4rem;
}

</style>