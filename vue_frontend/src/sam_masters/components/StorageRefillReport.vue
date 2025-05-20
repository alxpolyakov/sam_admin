<template>
  <div class="container-fluid">
    <div class="row" v-if="!newOnly">
      <div class="col-4 input-group input-group-sm">
        <div class="input-group-prepend">
          <span class="input-group-text">Даты</span>
        </div>
        <input type="date" class="form-control form-control-sm" v-model="dateFrom">
        <input type="date" class="form-control form-control-sm" v-model="dateTo">
        <div class="input-group-append">
          <button class="btn btn-primary btn-sm px-2" @click="initData()">Ok</button>
        </div>
      </div>
    </div>

    <div class="row mt-3">
      <div class="col-12">
        <div v-if="orders.length === 0" class="alert alert-info">
          Нет данных для отображения
        </div>

        <div class="accordion" id="ordersAccordion" v-else>
          <div class="card" v-for="(order, index) in orders" :key="order.id">
            <div class="card-header" :id="'heading' + index" data-toggle="collapse"
                 :data-target="'#collapse' + index" :aria-expanded="index === 0">
              <h6 class="title mb-0">
                Заявка #{{ order.id }} - {{ order.supplier_name || 'Без поставщика' }}
                ({{ formatDate(order.ts) }}

                <span v-if="order.confirmed" class="status-badge badge-accepted ml-2">
                  <i class="fas fa-check-circle"></i> Подтверждена
                </span>
                <span v-else class="status-badge badge-new ml-2">
                  <i class="fas fa-clock"></i> Черновик
                </span>
              </h6>
            </div>

            <div :id="'collapse' + index" class="collapse" :class="{show: index === 0}"
                 :aria-labelledby="'heading' + index" data-parent="#ordersAccordion">
              <div class="card-body p-2">
                <div class="d-flex mb-2 mt-4 ml-2">

                  <button class="btn btn-primary btn-sm" @click="saveOrder(order)"
                          v-if="!order.confirmed && Array.isArray(order.items) && order.items.length">
                    <i class="fa fa-save"></i> Сохранить изменения
                  </button>

                  <button class="btn btn-success btn-sm ml-3" @click="confirmOrder(order)"
                          v-if="!order.confirmed && hasValidItems(order)">
                    <i class="fas fa-check-circle"></i> Подтвердить
                  </button>

                  <div v-if="order.accept && order.accept.accepted_by" class="text-muted small">
                    Подтверждено: {{ formatDate(order.accept.ts) }} - {{ order.accept.accepted_by }}
                  </div>
                </div>

                <div class="table-responsive ml-4">
                  <table class="table table-sm table-bordered table-condensed width-auto">
                    <thead>
                    <tr>
                      <th class="w-auto">Товар</th>
                      <th class="w-auto">Артикул</th>
                      <th class="w-auto">Количество</th>
                      <th class="w-auto" v-if="!order.confirmed">Действия</th>
                    </tr>
                    </thead>
                    <tbody>
                    <tr v-for="item in order.items" :key="item.id">
                      <td class="text-nowrap">{{ item.item.sku }}</td>
                      <td class="text-nowrap">{{ item.item.id }}</td>
                      <td class="text-nowrap">
                        <input type="number" class="form-control form-control-sm d-inline-block"
                               style="width: 80px; height: 20px" v-model.number="item.qty"
                               :disabled="order.confirmed" min="0">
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

const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';

export default {
  name: 'StorageRefillReport',
  props: {
    newOnly: Boolean,
    toStorage: Boolean
  },
  data() {
    return {
      orders: [],
      dateFrom: moment().subtract(1, 'month').format('YYYY-MM-DD'),
      dateTo: moment().format('YYYY-MM-DD'),
      loading: false
    }
  },
  mounted() {
    this.initData();
  },
  methods: {
    async initData() {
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
      } catch (error) {
        console.error('Error loading orders:', error);
        this.$awn.alert('Ошибка при загрузке заявок');
      } finally {
        NProgress.done();
        this.loading = false;
      }
    },

    hasValidItems(order) {
      return order.items.some(item => item.qty > 0);
    },

    async removeItem(order, itemId) {
      NProgress.start();
      try {
        await axios.delete(`/api/supplier-orders/${order.id}/${itemId}/`);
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
                qty: item.qty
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
      NProgress.start();
      try {
        await axios.post(`/api/supplier-orders/${order.id}/confirm/`);
        this.$awn.success('Заявка успешно подтверждена');
        this.initData(); // Обновляем список
      } catch (error) {
        console.error('Error confirming order:', error);
        this.$awn.warning(error.response.data.message);
      } finally {
        NProgress.done();
      }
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

.accordion .card-header {
  cursor: pointer;
  background-color: #f8f9fa;
  padding: 0.5rem 1rem;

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
</style>