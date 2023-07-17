<template>
  <div class="container">
    <div class="row">
      <div class="col-12 form-group">
        <b-form-select v-model="catID"
                       :options="categories"
                       value-field="id"
                       text-field="name"
                       size="20"
        ></b-form-select>
      </div>
    </div>
    <h3>Групповые операции</h3>
    <div class="row">
      <div class="col-12 form-group">
        <label class="col-form-label control-label">
          Установить скидку от цены1
          <input v-model="multi_1_d" type="number" class="form-control">
        </label>
        <label class="col-form-label control-label">
          Установить скидку от цены2
          <input v-model="multi_2_d" type="number" class="form-control">
        </label>
        <label class="col-form-label control-label">
          Установить скидку2 от цены1
          <input v-model="multi_1_d2" type="number" class="form-control">
        </label>
        <label class="col-form-label control-label">
          Установить скидку2 от цены2
          <input v-model="multi_2_d2" type="number" class="form-control">
        </label>
      </div>
    </div>
    <div class="row">
      <div class="col-12 form-group">
        <hot-table :data="products" :settings="settings" ref="hotTableComponent"
                     :rowHeaders="true"
                     :colHeaders="true">
          <hot-column title="Группа" data="group_name" ></hot-column>
          <hot-column title="Артикул" data="sku" ></hot-column>
          <hot-column title="Цена1" data="price1" ></hot-column>
          <hot-column title="Цена2" data="price2" ></hot-column>

        </hot-table>
      </div>
    </div>

  </div>

</template>

<script>
const categories = JSON.parse(document.getElementById('key-types').innerText)
// const products = JSON.parse(document.getElementById('AllProducts').innerText)
// const productX = {}
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
import '@trevoreyre/autocomplete-vue/dist/style.css'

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


// const priceTypes = [
//   {value: 'S', label: 'Стандарт'},
//   {value: 'D', label: 'Скидка'},
//   {value: 'D2', label: 'Скидка2'},
// ]
// products.forEach(function (p) {
//   productX[p.id] = p
// })
export default {
  name: 'Products',
  components: {HotColumn, HotTable},
  data() {
    return {
      staticRoot: '',
      categories: categories,
      products: [],
      catID: null,
      multi_1_d: 1,
      multi_2_d: 1,
      multi_1_d2: 1,
      multi_2_d2: 1,
      settings: {
       height: 'auto',
        licenseKey: 'non-commercial-and-evaluation',
        colWidths: [400, 540, 80]
      }

    }
  },
  mounted() {
    this.getProducts()
  },
  methods: {
    getProducts(){
      let url = `/api/products/`
      if (this.catID){
        url = `/api/products/?cat_id=${this.catID}`
      }
      let self = this
      axios.get(url).then(function (resp) {
        self.products = resp.data
        self.products.unshift({id: null, name: "Все"})
      }).catch(function (err) {
        console.log(err)
      })
    }
  },
  computed: {
  },

}
</script>

<style scoped>

</style>
