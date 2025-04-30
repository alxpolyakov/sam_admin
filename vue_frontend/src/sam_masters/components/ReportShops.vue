<template>
  <div class="container-fluid">
    <div class="row">
      <div class="col-12 mb-1">
        <button class="btn btn-sm btn-secondary mb-2" @click="showShops=!showShops">
          <span v-text="showShops?'Скрыть':'Показать'"></span> мастерские
        </button>
      </div>
      <div class="col-12 mt-2" v-if="showShops">
        <div class="row">
          <div class="col-12">
            <button @click="checkAll()" class="btn btn-secondary mr-2">Выделить все</button>
            <button @click="unCheckAll()" class="btn btn-secondary">Снять выделение</button>
          </div>
        </div>
        <div class="row">
          <div class="col-12 form-group small mb-0" v-for="u in allShops" :key="u.id">
            <input type="checkbox" class="form-check-input" :id="'shop-'+u.id"
                   v-model="u.showReport">
            <label class="form-check-label" :for="'shop-'+u.id" v-text="getShopLabel(u)"></label>
          </div>
        </div>
      </div>
    </div>
    <div class="row mb-2">
      <div class="input-group col-6">
        <div class="input-group-prepend">
          <span class="input-group-text" id="">Диапазон дат</span>
        </div>
        <input type="date" class="form-control" v-model="dateFrom">
        <input type="date" class="form-control" v-model="dateTo">
        <div class="input-group-append">
          <button class="btn btn-outline-secondary" type="button" @click="getReport()">Показать</button>
        </div>
      </div>
      <div class="col-6 text-right">
        <a class="btn btn-outline-secondary" target="_blank"
           :href="`/api/reports/shops/?report=excel&dateFrom=${dateFrom}&dateTo=${dateTo}&shops=${sid.join(',')}`">
          <i class="fa fa-download"></i>
        </a>
      </div>
    </div>
    <div class="row">
      <table class="table-condensed table table-sm m-3" v-if="shops.length > 0">
        <thead>
        <tr>
          <th>№</th>
          <th>Мастерская</th>
          <th>Итого</th>
          <th>Наличные</th>
          <th>Безнал</th>
          <th>Карточка</th>
          <th>Услуги</th>
          <th>Продажа</th>
        </tr>
        </thead>
        <tbody>
        <tr v-for="(s, i) in shops" :key="s.id">
          <th v-text="i+1"></th>
          <td v-text="getShopLabel(s)"></td>
          <td v-text="formatNumber(s.total)"></td>
          <td v-text="formatNumber(s.cache)"></td>
          <td v-text="formatNumber(s.bank)"></td>
          <td v-text="formatNumber(s.card)"></td>
          <td v-text="formatNumber(s.services)"></td>
          <td v-text="formatNumber(s.goods)"></td>
        </tr>
        </tbody>
        <tfoot>
        <tr>
          <th colspan="2">Итого</th>
          <th v-text="formatNumber(totals.total)"></th>
          <th v-text="formatNumber(totals.cache)"></th>
          <th v-text="formatNumber(totals.bank)"></th>
          <th v-text="formatNumber(totals.card)"></th>
          <th v-text="formatNumber(totals.services)"></th>
          <th v-text="formatNumber(totals.goods)"></th>
        </tr>
        </tfoot>
      </table>
    </div>
    <div class="row mt-2 mb-2">
      <div class="col-12">
        <button class="btn btn-secondary mr-2" @click="expandAll(true)">Развернуть все</button>
        <button class="btn btn-secondary mr-2" @click="expandAll(false)">Свернуть все</button>
      </div>
    </div>
    <div class="row">
      <div class="accordion col-12">
        <div class="card" v-for="s in sid" :key="s">
          <div class="card-header" @click="toggleShopDetails(s)">
            <h6 class="title">
              {{ getShopLabel(allShopsX[s]) }}
              <span class="accicon">
            <i class="fas fa-angle-down rotate-icon"
               :class="{'rotate-180': allShopsX[s].showDetails}"></i>
          </span>
            </h6>
          </div>
          <div class="collapse" :class="{'show': allShopsX[s].showDetails}">
            <div class="card-body">
              <p class="mb-0">Отчет о выполненной работе с {{ formatDate(dateFrom) }} по {{ formatDate(dateTo) }}.
                Мастерская: {{ allShopsX[s].name }}</p>

              <div v-if="shopsX[s] === undefined && loadingShops.includes(s)" class="text-center py-3">
                <div class="spinner-border text-secondary" role="status">
                  <span class="sr-only">Загрузка...</span>
                </div>
              </div>
              <div v-else-if="shopsX[s] === undefined" class="text-center py-3">
                Данные не загружены
              </div>
              <table v-else class="table-condensed table table-sm width-auto">
                <thead>
                <tr>
                  <th>Дата</th>
                  <th>Итого</th>
                  <th>Наличные</th>
                  <th>Безнал</th>
                  <th>Карточка</th>
                  <th>Услуги</th>
                  <th>Продажа</th>
                  <th>Мастер</th>
                  <th>Доход мастера</th>
                </tr>
                </thead>
                <tbody>
                <tr v-for="(r, j) in shopsX[s].data" :key="j">
                  <td v-text="formatDate(r.date)"></td>
                  <td v-text="formatNumber(r.total)"></td>
                  <td v-text="formatNumber(r.cache)"></td>
                  <td v-text="formatNumber(r.bank)"></td>
                  <td v-text="formatNumber(r.card)"></td>
                  <td v-text="formatNumber(r.services)"></td>
                  <td v-text="formatNumber(r.goods)"></td>
                  <td v-text="r.master"></td>
                  <td v-text="formatNumber(r.salary)"></td>
                </tr>
                </tbody>
                <tfoot>
                <tr>
                  <th>Итого:</th>
                  <td>{{ formatNumber(shopsX[s].total.total) }}</td>
                  <td>{{ formatNumber(shopsX[s].total.cache) }}</td>
                  <td>{{ formatNumber(shopsX[s].total.bank) }}</td>
                  <td>{{ formatNumber(shopsX[s].total.card) }}</td>
                  <td>{{ formatNumber(shopsX[s].total.services) }}</td>
                  <td>{{ formatNumber(shopsX[s].total.goods) }}</td>
                  <td></td>
                  <td>{{ formatNumber(shopsX[s].total.salary) }}</td>
                </tr>
                </tfoot>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import moment from "moment/moment";
import axios from 'axios';
import NProgress from 'nprogress';
import 'nprogress/nprogress.css';

// Настройка NProgress
NProgress.configure({showSpinner: false});

let df = new Date()
df.setDate(1);
let dateFrom = `${df.getFullYear()}-${(df.getMonth() + 1 + '').padStart(2, '0')}-${('' + df.getDate()).padStart(2, '0')}`

let today = new Date();
let dateTo = `${today.getFullYear()}-${(today.getMonth() + 1 + '').padStart(2, '0')}-${('' + today.getDate()).padStart(2, '0')}`

const allShops = []
let allShopsX = {}
JSON.parse(document.getElementById('all-shops').innerText).forEach(function (s) {
  s.showReport = true
  s.showDetails = false;
  if (!s.show_report) {
    return
  }
  allShopsX[s.id] = s
  allShops.push(s)
})

axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';

export default {
  name: 'ReportShops',
  data() {
    return {
      isExpanding: false, // Флаг для отслеживания процесса раскрытия
      cancelExpanding: false, // Флаг для прерывания процесса
      user: JSON.parse(document.getElementById('userData').innerText),
      dateFrom: dateFrom,
      dateTo: dateTo,
      showShops: false,
      allShops: allShops,
      allShopsX: allShopsX,
      shops: [],
      sid: [],
      shopsX: {},
      loadingShops: [], // Массив для отслеживания загружающихся мастерских
      totals: {
        total: 0,
        cache: 0,
        bank: 0,
        card: 0,
        goods: 0,
        services: 0
      }
    }
  },
  mounted() {
    this.getReport()
  },
  methods: {
    async loadShopData(shopId) {
      this.loadingShops.push(shopId);
      try {
        const dateFrom = moment(this.dateFrom).format('YYYY-MM-DD');
        const dateTo = moment(this.dateTo).format('YYYY-MM-DD');
        const response = await axios.get(`/api/reports/shop/${shopId}/?dateFrom=${dateFrom}&dateTo=${dateTo}`);
        this.$set(this.shopsX, shopId, response.data);
      } catch (error) {
        console.error('Ошибка загрузки:', error);
      } finally {
        this.loadingShops = this.loadingShops.filter(id => id !== shopId);
      }
    },

    async toggleShopDetails(shopId) {
      // Если уже открыт - просто закрываем
      if (this.allShopsX[shopId].showDetails) {
        this.allShopsX[shopId].showDetails = false;
        return;
      }

      // Проверяем, не идет ли общий процесс раскрытия
      if (this.isExpanding) {
        return;
      }

      // Сразу открываем
      this.allShopsX[shopId].showDetails = true;

      // Загружаем данные если нужно
      if (this.shopsX[shopId] === undefined) {
        await this.loadShopData(shopId);
      }
    },

    async getReport() {
      if (this.dateFrom === null || this.dateTo === null) {
        return
      }

      NProgress.start();

      try {
        const dateFrom = moment(this.dateFrom).format('YYYY-MM-DD');
        const dateTo = moment(this.dateTo).format('YYYY-MM-DD');
        const sid = this.allShops.filter(s => s.showReport).map(s => s.id);
        this.sid = [...sid];

        // Сбрасываем данные при новом запросе
        this.shopsX = {};

        // Загружаем основной отчет
        const response = await axios.get(`/api/reports/shops/?dateFrom=${dateFrom}&dateTo=${dateTo}&shops=${sid.join(',')}`);
        this.shops = response.data;

        // Считаем итоги
        const keys = ['total', 'cache', 'bank', 'card', 'goods', 'services'];
        keys.forEach(k => this.totals[k] = 0);

        response.data.forEach(el => {
          keys.forEach(k => {
            this.totals[k] += parseFloat(el[k]);
          });
        });
      } catch (err) {
        console.error(err);
      } finally {
        NProgress.done();
      }
    },

    getShopLabel(shop) {
      return `${String(shop.sort)}-${shop.name}`;
    },

    formatNumber(n) {
      if (n === null) return '0.00';
      return (Math.round(n * 100) / 100).toFixed(2);
    },

    checkAll() {
      this.allShops.forEach(s => s.showReport = true);
    },

    unCheckAll() {
      this.allShops.forEach(s => s.showReport = false);
    },

    formatDate(value) {
      return moment(value).format('DD.MM.YYYY');
    },

    async expandAll(shouldExpand) {
      // Немедленно сворачиваем все при клике "Свернуть все"
      if (!shouldExpand) {
        // Сбрасываем флаги процесса раскрытия
        this.isExpanding = false;
        this.cancelExpanding = true;

        // Мгновенно закрываем все мастерские
        this.sid.forEach(id => {
          this.allShopsX[id].showDetails = false;
        });
        return;
      }

      // Если уже идет процесс раскрытия - ничего не делаем
      if (this.isExpanding) return;

      // Начинаем процесс раскрытия
      this.isExpanding = true;
      this.cancelExpanding = false;

      // Открываем и загружаем последовательно
      for (const shopId of this.sid) {
        // Проверяем флаг отмены
        if (this.cancelExpanding) break;

        this.allShopsX[shopId].showDetails = true;
        if (this.shopsX[shopId] === undefined) {
          await this.loadShopData(shopId);
        }
        await new Promise(resolve => setTimeout(resolve, 200));
      }

      // Завершаем процесс
      this.isExpanding = false;
    },
  },
  computed: {
    activeShopsID() {
      return this.allShops.filter(s => s.showReport).map(s => s.id);
    }
  }
}
</script>

<style scoped>
.rotate-icon {
  transition: transform 0.3s ease;
}

.rotate-180 {
  transform: rotate(180deg);
}

.card-header {
  cursor: pointer;
  padding: 0.5rem 0.5rem;
  height: 30px;
  align-items: center;
}

.h6, h6 {
  font-size: 14px;
}

.card .card-header h6:after {
  visibility: hidden;
}

.accicon {
  float: right;
}
</style>