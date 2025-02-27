<template>
  <div class="container">
    <div class="row align-items-center">
  <div class="col-auto">
    <div class="form-check">
      <input type="checkbox" class="form-check-input" name="show_stock" @change="send($event)">
      <label class="form-check-label">Показать нулевые остатки</label>
    </div>
  </div>
  <div class="col text-right">
    <a class="btn btn-outline-secondary mb-3" @click="exportToExcel">
      <i class="fa fa-download"></i>
    </a>
  </div>
</div>
    <div class="row" v-if="user.gids.indexOf('1')!==-1">
      <div class="col-2">
        <button class="btn btn-primary btn-block" @click="save()">Сохранить</button>
      </div>
      <div class="col-9 form-group">
        <select v-model="shopID" class="form-control">
          <option v-for="s in allShops" :key="s.id" :value="s.id" v-text="s.name"></option>
        </select>
      </div>
      <div class="col-1">
        <a
           class="btn btn-success btn-block" title="Сохранить" :href="downloadURL">
          <i class="fa fa-download" aria-hidden="true"></i>

        </a>
      </div>
    </div>
    <div class="row" v-if="message">
      <div class="col-12">
        <div class="alert alert-success alert-dismissible fade show" role="alert">
          {{ message }}
          <button type="button" class="close" data-dismiss="alert" aria-label="Закрыть">
            <span aria-hidden="true">&times;</span>
          </button>
        </div>
      </div>
    </div>
    <div class="row" v-if="user.gids.indexOf('1')!==-1">
      <div class="col-12">
          <hot-table :data="items" :settings="settings" ref="hotTableComponent"
                     :rowHeaders="true"
                     :colHeaders="true">
            <hot-column title="Группа" data="group_name" ></hot-column>
            <hot-column title="Артикул" data="sku" ></hot-column>
            <hot-column title="Количество" data="in_stock" ></hot-column>
          </hot-table>

      </div>
    </div>
    <div class="row" v-if="user.gids.indexOf('1')===-1">
      <div class="col-12">
        <table class="table table-striped table-sm">
          <thead>
            <tr>
              <th>№</th>
              <th>Группа</th>
              <th>Артикул</th>
              <th>Количество</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(x, i) in items" :key="i">
              <td>{{i+1}}</td>
              <td>{{x.group_name}}</td>
              <td>{{x.sku}}</td>
              <td>{{x.in_stock}}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>

</template>

<script>

// const products = JSON.parse(document.getElementById('AllProducts').innerText)
// const productX = {}
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
const currentShop = JSON.parse(document.getElementById('current-shop').innerText)
const allShops = JSON.parse(document.getElementById('all-shops').innerText)

import { HotTable, HotColumn } from '@handsontable/vue';
import { registerAllModules } from 'handsontable/registry';
import 'handsontable/dist/handsontable.full.css';

import {
  registerCellType, // cell types' registering function
  NumericCellType,
} from 'handsontable/cellTypes';

import {
  registerPlugin, // plugins' registering function
  UndoRedo,
} from 'handsontable/plugins';

registerCellType(NumericCellType);
registerPlugin(UndoRedo);

registerAllModules()


export default {
  name: 'ShopStock',
  data() {
    return {
      shopID: currentShop.id,
      allShops: allShops,
      items: [],
      message: null,
      error: null,
      settings: {
        height: 'auto',
        licenseKey: 'non-commercial-and-evaluation',
        colWidths: [400, 540, 80]
      },
      user: JSON.parse(document.getElementById('userData').innerText)
    }
  },
  components: {HotTable, HotColumn},
  mounted() {
    this.getStock()

  },
  methods: {
    exportToExcel() {
      if (!this.report) {
        alert("Нет данных для экспорта!");
        return;
      }
      axios.get(`/shop-stock/${self.shopID}/download/`)
    },

    getStock() {
      let self = this
      self.message = null
      self.error = null
      axios.get(`/api/shop-stock/${self.shopID}/`).then(function (resp) {
        self.items = resp.data
        self.$refs.hotTableComponent.hotInstance.loadData(self.items)
        console.log(resp.data[0])
      }).catch(function (err) {
        console.log(err);
      })
    },
    save() {
      let self = this;
      // console.log(self.items[0])
      let postData = []
      self.items.forEach(function (el) {
        postData.push({shop_id: el.shop_id, product_id: el.id, in_stock: el.in_stock})
      })
      axios.post(`/api/shop-stock/${self.shopID}/`, postData).then(function (resp) {
        self.message = 'Данные сохранены'
        self.items = resp.data
        self.$refs.hotTableComponent.hotInstance.loadData(self.items)
      }).catch(function (err) {
        console.error(err)
        this.message = null
        this.error = 'Не удалось сохранить данные'

      });
    },
    send(event) {
      let self = this
      axios.post(`/api/shop-stock/${this.shopID}/`, {show_all: !event.target.checked}).then(function (resp) {
        self.items = resp.data;
        self.$refs.hotTableComponent.hotInstance.loadData(self.items);
      }).catch(function (err) {
        console.error(err)
      });
    },
  },
  computed: {
    downloadURL(){
      return`${window.location.href}${this.shopID}/download/`
    }
  }
}
</script>

<style scoped>

</style>
