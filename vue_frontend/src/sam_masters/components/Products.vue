newProduct<template>
  <div class="container">
    <div class="row">
      <div class="col-12 input-group">
        <select v-model="catID" class="form-control" @change="setCategory()">
          <option>Выберите тип</option>
          <option v-for="x in categories" :key="x.id" :value="x.id" v-text="x.name"></option>
        </select>
        <div class="input-group-append">
          <button class="btn btn-outline-secondary" type="button"
                  @click="getProducts()">Показать
          </button>
        </div>
      </div>
    </div>
    <h3>Групповые операции</h3>
    <div class="row mb-3">
      <div class="col-2 ">
        <label class="col-form-label control-label">
          Цена
        </label>
        <div class="input-group">
          <input v-model="newPrice" type="number" class="form-control">
          <div class="input-group-append">
            <button class="btn btn-secondary" type="button"
                    @click="setPrice()">Ok
            </button>
          </div>
        </div>
      </div>
      <div class="col-2">
        <label class="col-form-label control-label">Скидка 1</label>
        <div class="input-group">
          <input v-model="multi_d" type="number" class="form-control">
          <div class="input-group-append">
            <button class="btn btn-secondary" type="button"
                    @click="setDiscount(1)">Ok
            </button>
          </div>
        </div>
      </div>
      <div class="col-2">
        <label class="col-form-label control-label">Скидка 2</label>
        <div class=" input-group">
          <input v-model="multi_d2" type="number" class="form-control">
          <div class="input-group-append">
            <button class="btn btn-secondary" @click="setDiscount(2)" type="button">Ok</button>
          </div>
        </div>
      </div>
      <div class="col-2">
        <label class="col-form-label control-label">Скидка 2</label>
        <div class=" input-group">
          <input v-model="stock" type="number" class="form-control">
          <div class="input-group-append">
            <button class="btn btn-secondary" @click="setStock()" type="button">Ok</button>
          </div>
        </div>
      </div>
      <div class="col-4 text-justify mt-1">
        <label class="d-block">&nbsp;</label>
        <button class="btn btn-info" data-toggle="modal" data-target="#add-product-modal">+&nbsp;товар</button> &nbsp;
        <div class="modal fade" id="add-product-modal" tabindex="-1" role="dialog"
             aria-labelledby="add-product-modal-lbl" aria-hidden="true">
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
                  <label>Цена</label>
                  <input type="text" class="form-control" v-model="newProduct.price">
                </div>
                <div class="form-group">
                  <label>Скидка</label>
                  <input type="text" class="form-control" v-model="newProduct.price_d">
                </div>
                <div class="form-group">
                  <label>Скидка 2</label>
                  <input type="text" class="form-control" v-model="newProduct.price_d2">
                </div>
                <div class="form-group">
                  <label>Количество</label>
                  <input type="text" class="form-control" v-model="newProduct.in_stock">
                </div>
              </div>
              <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-dismiss="modal">Закрыть</button>
                <button type="button" class="btn btn-primary" @click="addProduct()">Добавить</button>
              </div>
            </div>
          </div>
        </div>
        <button class="btn btn-info" data-toggle="modal" data-target="#add-group-modal">+&nbsp;группа</button> &nbsp;
        <div class="modal fade" id="add-group-modal" tabindex="-1" role="dialog" aria-labelledby="add-group-modal-lbl"
             aria-hidden="true">
          <div class="modal-dialog" role="document">
            <div class="modal-content">
              <div class="modal-header">
                <h5 class="modal-title" id="add-group-modal-lbl">Добавить группу</h5>
                <button type="button" class="close" data-dismiss="modal" aria-label="Close">
                  <span aria-hidden="true">&times;</span>
                </button>
              </div>
              <div class="modal-body text-left">
                <div class="form-group">
                  <label>Название</label>
                  <input type="text" class="form-control" v-model="newGroup.name">
                </div>
                <div class="form-group">
                  <label>Процент мастера</label>
                  <input type="number" class="form-control" v-model="newGroup.percent">
                </div>
                <div class="form-group">
                  <label>Тип продукции</label>
                  <select class="form-control" v-model="newGroup.product_type">
                    <option></option>
                    <option value="G">Реализация</option>
                    <option value="S">Услуга</option>
                  </select>
                </div>
              </div>
              <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-dismiss="modal">Закрыть</button>
                <button type="button" class="btn btn-primary" @click="addGroup()">Добавить</button>
              </div>
            </div>
          </div>
        </div>
        <button class="btn btn-primary" @click="saveProducts()">Сохранить</button>
      </div>
    </div>
    <div class="row mb-3">
      <div class="col-12" v-if="productType === 'S'">
        <hot-table :data="products" :settings="settings" ref="hotTableComponent"
                   :rowHeaders="true"
                   :colHeaders="true">
          <hot-column title="Артикул" data="sku"></hot-column>
          <hot-column title="Активен" data="is_active" :settings="cbSettings"></hot-column>
          <hot-column title="Складская позиция"
                      :settings="cbSettings" data="stock_only"></hot-column>
          <hot-column title="Цена" data="price2"></hot-column>
          <hot-column title="Скидка1" data="price2_d" :settings="numSettings"></hot-column>
          <hot-column title="Скидка2" data="price2_d2" :settings="numSettings"></hot-column>
          <hot-column title="Остаток" data="shop_stock"></hot-column>
        </hot-table>
      </div>
      <div class="col-12" v-if="productType === 'G'">
        <hot-table :data="products" :settings="settings" ref="hotTableComponent"
                   :rowHeaders="true"
                   :colHeaders="true">
          <hot-column title="Артикул" data="sku"></hot-column>
          <hot-column title="Активен" data="is_active" :settings="cbSettings"></hot-column>
          <hot-column title="Складская позиция" :settings="cbSettings" data="stock_only"></hot-column>
          <hot-column title="Цена" data="price1" :settings="numSettings"></hot-column>
          <hot-column title="Скидка1" data="price1_d" :settings="numSettings"></hot-column>
          <hot-column title="Скидка2" data="price1_d2" :settings="numSettings"></hot-column>
          <hot-column title="Остаток" data="shop_stock"></hot-column>
        </hot-table>
      </div>
    </div>
    <div class="row mb-3" v-if="category">
      <div class="col-3 form-group">
        <label>Название</label>
        <input type="text" class="form-control" v-model="category.name">
      </div>
      <div class="col-2 form-group">
        <label>Процент мастера</label>
        <input type="number" class="form-control" v-model="category.percent">
      </div>
      <div class="form-group col-3">
          <label>Тип продукции</label>
          <select class="form-control" v-model="category.product_type">
            <option></option>
            <option value="G">Реализация</option>
            <option value="S">Услуга</option>
          </select>
        </div>
      <div class="col-3 form-group">
        <label class="d-block">&nbsp;</label>
        <button class="btn btn-primary" @click="saveGroup()">Сохранить группу</button>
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

import {HotTable, HotColumn} from '@handsontable/vue';
import {registerAllModules} from 'handsontable/registry';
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
      newGroup: {
        name: null,
        percent: 0,
        product_type: null,
      },
      newProduct: {
        group: null,
        sku: null,
        price: 0,
        price_d: 0,
        price_d2: 0,
        type: null,
        is_active: true,
        in_stock: 0
      },
      newPrice: 0,
      stock: 0,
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
        dropdownMenu: {
          items: {
            option1: {
              name: 'Отметить все',
              callback: this.setChecked
            },
            option2: {
              name: 'Снять отметку',
              callback: this.setUnChecked
            },
          }
        },
        afterGetColHeader(col, TH) {
          if (col < 1 || col >= 3) {
            const button = TH.querySelector('.changeType');

            if (!button) {
              return;
            }

            button.parentElement.removeChild(button);
          }
        },
        licenseKey: 'non-commercial-and-evaluation',
        // colWidths: [250, 60, 90, 100, 100],
        // columns: [
        //   {data: 'sku', },
        //   {data: 'is_active', type: 'checkbox'}
        // ]
      },
      cbSettings: {
        type: 'checkbox',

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
    setChecked(key, options) {

      let idx ;
      console.log(options[0].start)
      if (options[0].start.col === 1){
        idx = 'is_active'
      } else if (options[0].start.col === 2) {
        idx = 'stock_only'
      }

      if(idx !== undefined){
        for(let c=0; c<this.products.length; c++){
          this.products[c][idx] = true
        }
        this.$refs.hotTableComponent.hotInstance.loadData(this.products)
      }
    },
    setUnChecked(key, options) {

      let idx ;
      console.log(options[0].start)
      if (options[0].start.col === 1){
        idx = 'is_active'
      } else if (options[0].start.col === 2) {
        idx = 'stock_only'
      }

      if(idx !== undefined){
        for(let c=0; c<this.products.length; c++){
          this.products[c][idx] = false
        }
        this.$refs.hotTableComponent.hotInstance.loadData(this.products)
      }
    },


    setPrice() {
      let pt = this.category.product_type
      let price = parseFloat(this.newPrice)
      this.products.forEach(function (p) {
        if (pt === 'S') {
          p.price1 = price
        } else {
          p.price2 = price
        }
      })
      this.$refs.hotTableComponent.hotInstance.loadData(this.products)
    },
    setDiscount(col) {
      let multi
      let suffix = '_d'
      if (col == 1) {
        multi = this.multi_d
      } else if (col === 2) {
        multi = this.multi_d2
        suffix = '_d2'
      }
      this.products.forEach(function (p) {
        p['price1' + suffix] = Math.round(p.price1 * 2 * multi / 100) / 2
        p['price2' + suffix] = Math.round(p.price2 * 2 * multi / 100) / 2
      })
      this.$refs.hotTableComponent.hotInstance.loadData(this.products)
    },
    setStock(){
      let self = this
      this.products.forEach(function (p) {
        console.log(self)
        p.shop_stock = self.stock;
      })
      self.$refs.hotTableComponent.hotInstance.loadData(self.products)

    },
    getProducts() {
      let url = `/api/products/`
      if (!this.catID) {
        this.products = []
        return
      }
      let self = this
      if (self.catID) {
        url = `/api/products/?cat_id=${self.catID}`
        self.categories.forEach(function (c) {
          if (c.id === parseInt(self.catID)) {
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
        if (c.id === self.newProduct.group) {
          pt = c.product_type
          self.newProduct.type = pt
        }
      })
      axios.put('/api/products/', self.newProduct).then(function () {
        alert('Продукт добавлен')
        self.newProduct.sku = null
        self.newProduct.price = null
        self.newProduct.price_d = null
        self.newProduct.price_d2 = null

        document.querySelector(".modal-backdrop").style.display = "none"
        document.getElementById("add-product-modal").style.display = "none"
        document.getElementById("add-product-modal").classList.remove("show")

        self.getProducts()
      }).catch(function (err) {
        console.log(err)
      })
    },
    saveProducts() {
      let self = this
      axios.post('/api/products/', self.products).then(function () {
        alert('Данные сохранены')
        self.getProducts()
      }).catch(function (err) {
        console.log(err)
      })
    },
    addGroup() {
      let self = this
      axios.put('/api/group/add/', self.newGroup).then(function () {
        axios.get('/api/group/').then(function (resp) {
          self.categories = resp.data
          alert('Группа сохранена')
        }).catch(function (err){
          console.log(err)
        })
      }).catch(function (err) {
        console.log(err)
      })
    },
    setCategory() {
      this.newProduct.group = this.catID
      for (let c = 0; c < this.categories.length; c++) {
        if (this.categories[c].id === this.catID) {
          this.category = this.categories[c];

          return
        }
      }
      // console.log(this.category)
    },
    saveGroup() {
      let self = this
      axios.post(`/api/group/${self.category.id}/edit/`, self.category).then(function () {
        axios.get('/api/group/').then(function (resp) {
          self.categories = resp.data
          alert('Группа сохранена')
        }).catch(function (err){
          console.log(err)
        })
        self.getProducts()
      })
    }
  },
  computed: {
    productType() {
      if (this.category) {
        return this.category.product_type
      }
      return 'G'
    }
  },

}
</script>

<style scoped>

</style>
