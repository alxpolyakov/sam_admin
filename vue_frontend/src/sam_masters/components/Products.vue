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
      <div class="col-2 ">
        <label class="col-form-label control-label">
          Установить цену
          </label>
          <div class="input-group">
          <input v-model="newPrice" type="number" class="form-control">
          <div class="input-group-append">
            <button class="btn btn-secondary" type="button"
            @click="setPrice()">Ok</button>
          </div>
          </div>
      </div>
      <div class="col-2">
        <label class="col-form-label control-label">
          Установить скидку 1
          </label>
          <div class="input-group">
          <input v-model="multi_d" type="number" class="form-control">
          <div class="input-group-append">
            <button class="btn btn-secondary" type="button"
            @click="setDiscount(1)">Ok</button>
          </div>
          </div>
      </div>
      <div class="col-2">
        <label class="col-form-label control-label">
          Скидка 2
          </label>
        <div class=" input-group">
          <input v-model="multi_d2" type="number" class="form-control">
          <div class="input-group-append">
            <button class="btn btn-secondary" @click="setDiscount(2)" type="button">Ok</button>
          </div>
        </div>
      </div>
      <div class="col-2 text-right">
        <label class="d-block">&nbsp;</label>
        <button class="btn btn-info" data-toggle="modal" data-target="#add-product-modal">+&nbsp;товар</button>
        <div class="modal fade" id="add-product-modal" tabindex="-1" role="dialog" aria-labelledby="add-product-modal-lbl" aria-hidden="true">
          <div class="modal-dialog" role="document">
            <div class="modal-content">
              <div class="modal-header">
                <h5 class="modal-title" id="add-product-modal-lbl">Добавить продукт</h5>
                <button type="button" class="close" data-dismiss="modal" aria-label="Close">
                  <span aria-hidden="true">&times;</span>
                </button>
              </div>
              <div class="modal-body text-left">
                <div class="form-group">
                  <label>Тип</label>
                  <select v-model="newProduct.group" class="form-control">
                  <option v-for="x in categories" :key="x.id" :value="x.id" v-text="x.name"></option>
                </select>
                </div>
                <div class="form-group">
                  <label>Артикул</label>
                  <input type="text" class="form-control" v-model="newProduct.sku">
                </div>
                <div class="form-group">
                  <label>Реализация</label>
                  <input type="text" class="form-control" v-model="newProduct.price1">
                </div>
                <div class="form-group">
                  <label>Реализация - скидка</label>
                  <input type="text" class="form-control" v-model="newProduct.price1_d">
                </div>
                <div class="form-group">
                  <label>Реализация - скидка 2</label>
                  <input type="text" class="form-control" v-model="newProduct.price1_d2">
                </div>


              </div>
              <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-dismiss="modal">Закрыть</button>
                <button type="button" class="btn btn-primary" @click="addProduct()">Добавить</button>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div class="col-2 text-right">
        <label class="d-block">&nbsp;</label>
        <button class="btn btn-info" data-toggle="modal" data-target="#add-group-modal">+&nbsp;группа</button>
      </div>
      <div class="col-2 text-right" >
        <label class="d-block">&nbsp;</label>
        <button class="btn btn-primary" @click="saveProducts()">Сохранить</button>
      </div>
    </div>

    <div class="row mb-5">
      <div class="col-12" v-if="productType === 'S'">
        <hot-table :data="products" :settings="settings" ref="hotTableComponent"
                     :rowHeaders="true"
                     :colHeaders="true">
          <hot-column title="Артикул" data="sku" ></hot-column>
          <hot-column title="Активен" data="is_active" :settings="cbSettings" ></hot-column>
          <hot-column title="Складская позиция" :settings="cbSettings" data="stock_only"></hot-column>
          <hot-column  title="Цена" data="price2" ></hot-column>
          <hot-column title="Скидка1" data="price2_d" :settings="numSettings"></hot-column>
          <hot-column title="Скидка2" data="price2_d2" :settings="numSettings"></hot-column>
          <hot-column title="Остаток" data="shop_stock" ></hot-column>
        </hot-table>
      </div>
      <div class="col-12" v-if="productType === 'G'">
        <hot-table :data="products" :settings="settings" ref="hotTableComponent"
                     :rowHeaders="true"
                     :colHeaders="true">
          <hot-column title="Артикул" data="sku" ></hot-column>
          <hot-column title="Активен" data="is_active" :settings="cbSettings" ></hot-column>
          <hot-column title="Складская позиция" :settings="cbSettings" data="stock_only"></hot-column>
          <hot-column  title="Цена" data="price1" :settings="numSettings"></hot-column>
          <hot-column title="Скидка1" data="price1_d" :settings="numSettings"></hot-column>
          <hot-column title="Скидка2" data="price1_d2" :settings="numSettings"></hot-column>
          <hot-column title="Остаток" data="shop_stock" ></hot-column>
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


export default {
  name: 'Products',
  components: {HotColumn, HotTable},
  data() {
    return {
      newProduct: {
        group: null,
        sku: null,
        price1: 0,
        price2: 0,
        price1_d: 0,
        price2_d: 0,
        price1_d2: 0,
        price2_d2: 0,
        type: null
      },
      newPrice: 0,
      staticRoot: '',
      categories: categories,
      products: [],
      category: null,
      catID: null,
      multi_d: 100,
      multi_d2: 100,
      settings: {
       height: 'auto',
        manualColumnResize: true,
      licenseKey: 'non-commercial-and-evaluation',
        // colWidths: [250, 60, 90, 100, 100],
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
    setPrice() {
      let pt = this.category.product_type
      let price = parseFloat(this.newPrice)
      this.products.forEach(function (p) {
        if(pt==='S') {
          p.price1 = price
        } else {
          p.price2 = price
        }
      })
      this.$refs.hotTableComponent.hotInstance.loadData(this.products)
    },
    setDiscount(col){
      let multi
      let suffix = '_d'
      if(col == 1){
        multi = this.multi_d
      } else if (col ===2){
        multi = this.multi_d2
        suffix = '_d2'
      }
      this.products.forEach(function (p) {
        p['price1' + suffix] = Math.round(p.price1*2*multi/100)/2
        p['price2' + suffix] = Math.round(p.price2*2*multi/100)/2
      })
      this.$refs.hotTableComponent.hotInstance.loadData(this.products)
    },
    getProducts(){
      let url = `/api/products/`
      if(!this.catID) {
        this.products = []
        return
      }
      let self = this
      if (self.catID){
        url = `/api/products/?cat_id=${self.catID}`
        self.categories.forEach(function (c) {
          if(c.id===parseInt(self.catID)){
            self.category = c;
          }
        })
      }

      axios.get(url).then(function (resp) {
        self.products = resp.data
        console.log(self.products)
        self.$refs.hotTableComponent.hotInstance.loadData(self.products)
        // self.products.unshift({id: null, name: "Все"})
      }).catch(function (err) {
        console.log(err)
      })
    },
    addProduct() {
      let self = this;
      let pt
      self.categories.forEach(function (c) {
        if(c.id === self.newProduct.group){
          pt = c.product_type
          self.newProduct.type = pt
        }
      })
      axios.put('/api/products/', self.newProduct).then(function () {
        alert('Продукт добавлен')
        self.newProduct = {
          group: null,
          sku: null,
          price1: 0,
          price2: 0,
          price1_d: 0,
          price2_d: 0,
          price1_d2: 0,
          price2_d2: 0,
          type: null
        }
        document.querySelector(".modal-backdrop").style.display = "none"
        document.getElementById("add-product-modal").style.display = "none"
        document.getElementById("add-product-modal").classList.remove("show")

        self.getProducts()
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
    productType(){
      if(this.category) {
        return this.category.product_type
      }
      return 'G'
    }
  },

}
</script>

<style scoped>

</style>
