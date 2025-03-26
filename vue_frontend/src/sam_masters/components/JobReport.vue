<template>
  <div class="container-fluid">
    <div class="row">
      <div class="list-group list-group-horizontal-sm">
        <div class="d-inline-flex">
          <div class="list-group-item p-1 ml-3">
            <input type="date" class="form input-sm" v-model="dateFrom">
          </div>
          <div class="list-group-item p-1 ml-0">
            <input type="date" class="form input-sm" v-model="dateTo">
          </div>
          <div class="list-group-item p-1 ml-0">
            <button class="btn btn-info btn-z" type="button" @click="getReport()">
              <i class="fa fa-refresh align-content-center"></i>
            </button>
          </div>
        </div>
      </div>
      <div class="list-group-item p-1 ml-3">
        <a class="btn btn-info btn-z" @click="exportToExcel">

          <i class="fa fa-download"></i>
        </a>
      </div>
    </div>
    <div class="row mt-2">
      <div class="col-12">
        <table class="table table-sm table-striped table-responsive" id="data-table">
          <thead>
          <tr>
            <th colspan="5"></th>
            <th colspan="2" class="text-center text-service">УСЛУГИ</th>
            <th colspan="2" class="text-center text-goods">ПРОДАЖА</th>
            <th colspan="5"></th>
          </tr>
          <tr>
            <th>№</th>
            <th>Группа</th>
            <th>Наименование</th>
            <th>Вид оплаты</th>
            <th>Кол-во</th>
            <th class="text-service">Цена</th>
            <th class="text-service">Сумма</th>
            <th class="text-goods">Цена</th>
            <th class="text-goods">Сумма</th>
            <th>З/п</th>
            <th>Мастер</th>
            <th>Мастерская</th>
            <th>Дата</th>
            <th>Время</th>
          </tr>
          </thead>
          <tbody v-if="report && report.orders.length > 0">
          <tr v-for="(item, idx) in report.orders" :key="idx">
            <td>{{ idx + 1 }}</td>
            <td>
              <TruncatedText :fullString="item.product.group_name" :maxLength="45"/>
            </td>

            <td>
              <TruncatedText :fullString="item.name" :maxLength="35"/>
            </td>
            <td>
              <span v-if="item.payment_type === 'N'">
                Наличные
              </span>
              <span v-if="item.payment_type === 'B'">
                Безналичный
              </span>
              <span v-if="item.payment_type === 'K'">
                Карточка
              </span>
              <div v-if="item.waste_qty > 0" class="text-danger">Брак: {{ item.waste_qty }}шт</div>
              <div v-if="item.back_qty > 0" class="text-danger">Возврат: {{ item.back_qty }}шт</div>
            </td>
            <td>{{ item.quantity }}</td>
            <td class="text-service">{{ item.product.price2 }}</td>
            <td class="text-service">{{ item.total2 }}</td>
            <td class="text-goods">{{ item.product.price1 }}</td>
            <td class="text-goods">{{ item.total1 }}</td>
            <td>{{ item.worker_sub_total }}</td>
            <td>
              <TruncatedText :fullString="item.user.username" :maxLength="15"/>
            </td>
            <td>
              <TruncatedText :fullString="item.shop.name" :maxLength="15"/>
            </td>
            <td>{{ formatDate(item.ts).split(' ')[0] }}</td>
            <td :title="formatDate(item.ts)">{{ formatDate(item.ts).split(' ')[1] }}</td>
          </tr>
          </tbody>
          <tbody v-else>
          <tr>
            <td colspan="14" class="text-center">Нет данных для отображения.</td>
          </tr>
          </tbody>
          <tbody>
          <tr>
            <th colspan="5"></th>
            <th colspan="2" class="text-service text-center">Услуги</th>
            <th colspan="2" class="text-goods text-center">Продажа</th>
            <td colspan="5">З/П</td>
          </tr>
          <tr>
            <th colspan="6" class="text-nowrap text-right text-service">∑ нал</th>
            <td colspan="" class="text-service">{{
                report && report.cacheTotal2 ? report.cacheTotal2.toFixed(2) : 0
              }}
            </td>
            <th colspan="" class="text-nowrap text-right text-goods">∑ нал</th>
            <td colspan="" class="text-goods">{{
                report && report.cacheTotal1 ? report.cacheTotal1.toFixed(2) : 0
              }}
            </td>
            <td colspan="5"></td>
          </tr>
          <tr>
            <th colspan="6" class="text-right text-service">∑ карта</th>
            <td colspan="" class="text-service">{{
                report && report.cardTotal2 ? report.cardTotal2.toFixed(2) : 0
              }}
            </td>
            <th colspan="" class="text-right text-nowrap text-goods">∑ карта</th>
            <td colspan="" class="text-goods">{{ report && report.cardTotal1 ? report.cardTotal1.toFixed(2) : 0 }}</td>
            <td colspan="5"></td>
          </tr>
          <tr>
            <th colspan="6" class="text-right text-nowrap text-service">∑ безнал</th>
            <td colspan="" class="text-service">{{
                report && report.bankTotal2 ? report.bankTotal2.toFixed(2) : 0
              }}
            </td>
            <th colspan="" class="text-right text-nowrap text-goods">∑ безнал</th>
            <td colspan="" class="text-goods">{{ report && report.bankTotal1 ? report.bankTotal1.toFixed(2) : 0 }}</td>
            <td colspan="5"></td>
          </tr>
          <tr>
            <th colspan="6" class="text-right text-service">Итого</th>
            <td colspan="" class="text-service">{{ report && report.total2 ? report.total2.toFixed(2) : 0 }}</td>
            <th class="text-goods">Итого</th>
            <td class="text-goods">{{ report && report.total1 ? report.total1.toFixed(2) : 0 }}</td>
            <td colspan="5">{{ report && report.workerTotal ? report.workerTotal.toFixed(2) : 0 }}</td>
          </tr>
          <tr>
            <th colspan="6"></th>
            <th colspan="" class="text-right text-nowrap">∑ нал</th>
            <td colspan="2">
              {{
                report && report.cacheTotal1 && report.cacheTotal2 ? (report.cacheTotal1 + report.cacheTotal2).toFixed(2) : 0
              }}
            </td>
            <td colspan="6"></td>
          </tr>
          <tr>
            <th colspan="6"></th>
            <th colspan="" class="text-right text-nowrap">∑ карта</th>
            <td colspan="2">
              {{
                report && report.cardTotal1 && report.cardTotal2 ? (report.cardTotal1 + report.cardTotal2).toFixed(2) : 0
              }}
            </td>
            <td colspan="6"></td>
          </tr>
          <tr>
            <th colspan="6"></th>
            <th colspan="" class="text-right text-nowrap">∑ безнал</th>
            <td colspan="2">
              {{
                report && report.bankTotal1 && report.bankTotal2 ? (report.bankTotal1 + report.bankTotal2).toFixed(2) : 0
              }}
            </td>
            <td colspan="6"></td>
          </tr>
          <tr>
            <th colspan="6"></th>
            <th colspan="" class="text-right text-nowrap">Всего</th>
            <td colspan="2">
              {{
                report && report.goodsTotal && report.serviceTotal ? (report.goodsTotal + report.serviceTotal).toFixed(2) : 0
              }}
            </td>
            <td colspan="6"></td>
          </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>

</template>

<script>

import NProgress from 'nprogress';
import 'nprogress/nprogress.css';
import TruncatedText from '././snippets/TruncaterdText';

// const products = JSON.parse(document.getElementById('AllProducts').innerText)
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
const moment = require('moment');

const priceTypes = [
  {value: 'S', label: 'Стандарт'},
  {value: 'D', label: 'Скидка'},
  {value: 'D2', label: 'Скидка2'},
]
// products.forEach(function (p) {
//   productX[p.id] = p
// })
export default {
  name: 'JobReport',
  components: {
    TruncatedText,
  },
  data() {
    return {
      staticRoot: '',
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
      currentQty: 1
    }
  },
  mounted() {
    this.getReport()
  },
  methods: {

    exportToExcel() {
      NProgress.start();
      let self = this;
      let dateFrom = moment(self.dateFrom).format('YYYY-MM-DD');
      let dateTo = moment(self.dateTo).format('YYYY-MM-DD');

      axios.get(`/api/shop/report/?dateFrom=${dateFrom}&dateTo=${dateTo}&area=user&export=excel`)
          .then(function (resp) {
            const filename = resp.data.filename;
            const fileContent = resp.data.file;

            // Декодируем файл из base64
            const byteCharacters = atob(fileContent);
            const byteNumbers = new Array(byteCharacters.length);
            for (let i = 0; i < byteCharacters.length; i++) {
              byteNumbers[i] = byteCharacters.charCodeAt(i);
            }
            const byteArray = new Uint8Array(byteNumbers);
            const blob = new Blob([byteArray], {type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'});

            // Создаем ссылку для скачивания
            const url = window.URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.setAttribute('download', filename);
            document.body.appendChild(link);
            link.click();

            // Удаляем ссылку после скачивания
            document.body.removeChild(link);
            window.URL.revokeObjectURL(url);

            self.$awn.success('Отчет скачан');
            NProgress.done();
          })
          .catch(function (err) {
            console.log(err);
            self.$awn.alert('Ошибка при скачивании отчета');
            NProgress.done();
          });
    },
    formatDate(value) {
      return moment(value).format('DD.MM.YYYY kk:mm:ss')
    },

    deleteOrder: function (item) {
      let self = this
      if (confirm('Удалить запись?')) {
        axios.delete(`/api/order/${item.id}/`).then(function () {
          self.getReport()
        }).catch(function (err) {
          console.log(err)
        })
      }
    },
    makeRequest(item) {
      let self = this
      let qty = prompt('Введите количество для заявки:')
      axios.put(`/api/order/${item.id}/`, {request: qty}).then(function () {
        alert('Заявка принята.')
        self.getReport()
      })
    },

    getReport: function () {
      NProgress.start();
      let self = this;
      let dateFrom = moment(self.dateFrom).format('YYYY-MM-DD');
      let dateTo = moment(self.dateTo).format('YYYY-MM-DD');
      axios.get(`/api/shop/report/?dateFrom=${dateFrom}&dateTo=${dateTo}&area=user`).then(function (resp) {
        console.log(resp.data)
        NProgress.done();

        self.report = resp.data
      }).catch(function (err) {
        console.log(err)
      })
    },
    delItem(idx) {
      console.log(idx)
      this.order.items.splice(idx, 1);
    },
  },
  computed: {
    orderTotal: function () {
      if (!this.order) {
        return [0, 0]
      }
      let total1 = 0;
      let total2 = 0;
      let price1 = 0;
      let price2 = 0;
      let item
      for (let c = 0; c < this.order.items.length; c++) {
        item = this.order.items[c]
        if (item.priceType.value == 'S') {
          price1 = item.price1
          price2 = item.price2
        } else if (item.priceType.value == 'D') {
          price1 = item.price1_d
          price2 = item.price2_d
        } else if (item.priceType.value == 'D2') {
          price1 = item.price1_d2
          price2 = item.price2_d2
        }

        total1 += price1 * item.qty
        total2 += price2 * item.qty
      }
      return [total1, total2]
    }
  },

}
</script>

<style scoped>


.h500 {
  height: 500px;
  overflow-y: scroll;
}

.gray {
  color: #888
}

td.btn-group-xs {
  padding-left: 0.05rem;
  padding-right: 0.05rem;
}

.btn-z {
  padding-top: 0.05rem;
  padding-bottom: 0.05rem;
}

.mt--5 {
  margin-top: -1.25rem;
}

.text-service {
  color: #0000FF
}

.text-goods {
  color: #008000
}

.list-group-item {
  border: 0;
}
</style>
