<template>
  <div class="container-fluid">
    <div class="row">
      <div class="col-12 input-group">
        <div class="input-group-prepend">
          <span class="input-group-text" id="">Диапазон дат</span>
        </div>
        <input type="date" class="form-control" v-model="dateFrom">
        <input type="date" class="form-control" v-model="dateTo">
        <div class="input-group-append">
          <button class="btn btn-outline-secondary" type="button" @click="getReport()">Показать</button>
        </div>
      </div>
    </div>
    <div class="row mt-3" >
      <div class="col-12">
        <table class="table table-sm table-sm small">
          <thead>
          <tr>
            <th colspan="9"></th>
            <th colspan="2" class="text-center">Касса 1</th>
            <th colspan="2"  class="text-center">Касса 2</th>
            <th colspan="3"></th>
          </tr>
          <tr>
            <th>№</th>
            <th></th>
            <th></th>
            <th></th>
            <th></th>
            <th>Время</th>
            <th>Группа</th>
            <th>Наименование</th>
            <th>Кол</th>
            <th>Цена&nbsp;1</th>
            <th>Сумма</th>
            <th>Цена&nbsp;2</th>
            <th>Сумма</th>
            <th>З/п</th>
            <th>Мастер</th>
          </tr>
          </thead>
          <tbody v-if="report && report.orders.length > 0">
          <tr v-for="(item, idx) in report.orders" :key="idx">
            <td>{{ idx+1 }}</td>
            <td class="btn-group-xs">
              <button class="btn btn-xs btn-danger" title="Удалить запись"
                      @click="deleteOrder(item)">
                <i class="fa-solid fa-trash"></i>
              </button>

            </td>
            <td class="btn-group-xs">
              <button class="btn btn-secondary btn-xs"
                      title="Пометить как брак"
                      @click="makeWaste(item)"
              >
                <i class="fa fa-arrows-rotate"></i>
              </button>
            </td>
            <td class="btn-group-xs">
              <button class="btn btn-dark btn-xs"
                      title="Пометить как возврат"
                      @click="moneyBack(item)"
              >
                <i class="fa fa-backward"></i>
              </button>
            </td>
            <td class="btn-group-xs">
              <button class="btn btn-primary btn-sm btn-z"
                      title="Заявка" @click="makeRequest(item)"
              >
                z
              </button>
            </td>
            <td :title="formatDate(item.ts)">{{ formatDate(item.ts).split(' ')[1] }}</td>
            <td>{{ item.product.group_name }}</td>
            <td>
              {{ item.name }}
              <div v-if="item.waste_qty > 0" class="text-danger">Брак: {{item.waste_qty}}шт</div>
              <div v-if="item.back_qty > 0" class="text-danger">Возврат: {{item.back_qty}}шт</div>
            </td>
            <td>{{ item.quantity }}</td>
            <td>{{ item.product.price1 }}</td>
            <td>{{ item.total1 }}</td>
            <td>{{ item.product.price2 }}</td>
            <td>{{ item.total2 }}</td>
            <td>{{item.worker_sub_total}}</td>
            <td>{{item.user.username}}</td>
          </tr>
          </tbody>
          <tbody v-if="report && report.orders.length === 0">
          <tr>
            <td colspan="12">Нет продаж</td>
          </tr>
          </tbody>
          <tfoot  v-if="report">
          <tr>
            <td colspan="10">Итого</td>
            <td>{{ report.total1.toFixed(2) }}</td>
            <td>&nbsp;</td>
            <td colspan="3">{{ report.total2.toFixed(2) }}</td>

          </tr>
          <tr>
            <td colspan="12">Итого нал</td>
            <td colspan="3">{{ report.cacheTotal.toFixed(2) }}</td>
          </tr>
          <tr>
            <td colspan="12">Итого карта</td>
            <td colspan="3">{{ report.cardTotal.toFixed(2) }}</td>
          </tr>
          <tr>
            <td colspan="12">Итого безнал</td>
            <td colspan="">{{ report.bankTotal.toFixed(2) }}</td>
            <td></td>
          </tr>
          </tfoot>
        </table>
      </div>
    </div>
  </div>

</template>

<script>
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
  components: {},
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
      searchedProducts:[],
      productsQuery: null,
      selectedProduct: null,
      currentQty: 1
    }
  },
  mounted() {
    this.getReport()
  },
  methods: {

    formatDate(value) {
      return moment(value).format('DD.MM.YYYY kk:mm:ss')
    },


    deleteOrder: function(item){
      let self = this
      if(confirm('Удалить запись?')) {
        axios.delete(`/api/order/${item.id}/`).then(function () {
          self.getReport()
        }).catch(function (err) {
          console.log(err)
        })
      }
    },


    makeRequest(item){
      let self = this
      let qty = prompt('Введите количество для заявки:')
      axios.put(`/api/order/${item.id}/`, {request: qty}).then(function () {
          alert('Заявка принята.')
          self.getReport()
        })
    },

    getReport: function () {
      let self = this;
      let dateFrom = moment(self.dateFrom).format('YYYY-MM-DD');
      let dateTo = moment(self.dateTo).format('YYYY-MM-DD');
      axios.get(`/api/shop/report/?dateFrom=${dateFrom}&dateTo=${dateTo}`).then(function (resp) {
        console.log(resp.data)
        self.report = resp.data
      }).catch(function (err) {
        console.log(err)
      })
    },
    delItem(idx){
      console.log(idx)
      this.order.items.splice(idx, 1);
    },
 },
  computed: {
    orderTotal: function () {
      if(!this.order) {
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
.btn-group-xs > .btn-xs {
  padding: .25rem .25rem;
  font-size: .875rem;
  line-height: .5;
  border-radius: .2rem;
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
</style>
