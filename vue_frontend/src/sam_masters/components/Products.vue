<template>
  <div class="container">
    <div class="row">
      <div class="col-12 input-group">
        <select v-model="catID" class="form-control">
          <option>Выберите тип</option>
          <option v-for="x in categories" :key="x.id" :value="x.id" v-text="x.name"></option>
        </select>
        <div class="input-group-append">
          <button class="btn btn-outline-secondary" type="button"
          @click="getProducts()">Показать</button>
        </div>
      </div>
    </div>
    <h3>Групповые операции</h3>
    <div class="row mb-3">
      <div class="col-3 ">
        <label class="col-form-label control-label">
          Установить скидку от цены1
          </label>
          <div class="input-group">
          <input v-model="multi_1_d" type="number" class="form-control">
          <div class="input-group-append">
            <button class="btn btn-secondary" type="button"
            @click="setDiscount(1 , 1)">Ok</button>
          </div>
          </div>

      </div>
      <div class="col-3">
        <label class="col-form-label control-label">
          Установить скидку от цены2
          </label>
        <div class=" input-group">
          <input v-model="multi_2_d" type="number" class="form-control">
          <div class="input-group-append">
            <button class="btn btn-secondary" @click="setDiscount(2, 1)" type="button">Ok</button>
          </div>
        </div>


      </div>
      <div class="col-3 input-group">
        <label class="col-form-label control-label">
          Установить скидку2 от цены1</label>
           <div class=" input-group">
          <input v-model="multi_1_d2" type="number" class="form-control">
        <div class="input-group-append">
            <button class="btn btn-secondary" type="button"
            @click="setDiscount(1, 2)">Ok</button>
          </div>
           </div>
      </div>
      <div class="col-3 input-group">
        <label class="col-form-label control-label">
          Установить скидку2 от цены2</label>
         <div class=" input-group">
          <input v-model="multi_2_d2" type="number" class="form-control">
        <div class="input-group-append">
            <button class="btn btn-secondary" type="button" @click="setDiscount(2, 2)">Ok</button>
          </div>
         </div>
      </div>
    </div>
    <div class="row mb-4">
      <button class="btn btn-primary">Сохранить</button>
    </div>
    <div class="row">
      <div class="col-12 form-group">
        <hot-table :data="products" :settings="settings" ref="hotTableComponent"
                     :rowHeaders="true"
                     :colHeaders="true">
          <hot-column title="Артикул" data="sku" ></hot-column>
          <hot-column title="Активен" data="is_active" :settings="cbSettings" ></hot-column>
          <hot-column title="Цена1" data="price1" :settings="numSettings"></hot-column>
          <hot-column title="Цена2" data="price2" :settings="numSettings"></hot-column>
          <hot-column title="Цена1 скидка" data="price1_d" :settings="numSettings"></hot-column>
          <hot-column title="Цена2 скидка" data="price2_d" :settings="numSettings"></hot-column>
          <hot-column title="Цена1 скидка2" data="price1_d2" :settings="numSettings"></hot-column>
          <hot-column title="Цена2 скидка2" data="price2_d2" :settings="numSettings"></hot-column>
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
    CheckboxCellType,
} from 'handsontable/cellTypes';

import {
  registerPlugin, // plugins' registering function
  UndoRedo,
} from 'handsontable/plugins';

registerCellType(NumericCellType);
registerCellType(CheckboxCellType)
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
      multi_1_d: 100,
      multi_2_d: 100,
      multi_1_d2: 100,
      multi_2_d2: 100,
      settings: {
       height: 'auto',
        licenseKey: 'non-commercial-and-evaluation',
        colWidths: [250, 60, 60, 90, 90, 100, 100, 100],
        // columns: [
        //   {data: 'sku', },
        //   {data: 'is_active', type: 'checkbox'}
        // ]
      },
      cbSettings: {
        type: 'checkbox'
      },
      numSettings: {
        type: 'numeric',
        numericFormat: {
          pattern: '00.00',
          culture: 'ru-RU',
        }

      }
    }
  },
  mounted() {
    this.getProducts()
  },
  methods: {
    setDiscount(col, idx){
      let multi
      let price_idx= 'price1'
      let suffix = '_d'
      if(idx === 1 && col == 1){
        multi = this.multi_1_d
      } else if (idx===1 && col ===2){
        multi = this.multi_2_d
        price_idx= 'price2'
      } else if (idx === 2 && col ===1) {
        multi = this.multi_1_d2
        suffix = '_d2'
      } else if (idx===2 && col===2) {
        multi = this.multi_2_d2
        price_idx= 'price2'
        suffix = '_d2'
      }
      console.log(price_idx, suffix)
      this.products.forEach(function (p) {
        console.log(p[price_idx + suffix])
        p[price_idx + suffix] = Math.round(p[price_idx]*2*multi/100)/2
      })
      this.$refs.hotTableComponent.hotInstance.loadData(this.products)
    },
    getProducts(){
      let url = `/api/products/`
      if(!this.catID) {
        this.products = []
        return
      }
      if (this.catID){
        url = `/api/products/?cat_id=${this.catID}`
      }
      let self = this
      axios.get(url).then(function (resp) {
        self.products = resp.data
        self.$refs.hotTableComponent.hotInstance.loadData(self.products)
        // self.products.unshift({id: null, name: "Все"})
      }).catch(function (err) {
        console.log(err)
      })
    },
    saveProducts(){
      let self = this
      axios.post('/api/products/', self.products).then(function (resp) {
        self.products = resp.data
        self.$refs.hotTableComponent.hotInstance.loadData(self.products)
        alert('Данные сохранены')
      }).catch(function (err){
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
