saveGroupnewProduct
<template>
  <div class="container">
    <div class="row">
      <div class="col-12">
        <ul class="nav nav-tabs">
          <li class="nav-item">
            <a class="nav-link active" data-toggle="tab" href="#products">Продукция</a>
          </li>
          <li class="nav-item">
            <a class="nav-link" data-toggle="tab" href="#groups">Группы</a>
          </li>
        </ul>
        <div class="tab-content mt-2">
          <div id="products" class="tab-pane active">
            <div class="row">
              <div class="col-12 input-group">
                <select v-model="catID" class="form-control" @change="setCategory()">
                  <option v-for="x in categories" :key="x.id" :value="x.id" v-text="x.name"></option>
                </select>
                <div class="input-group-append">
                  <button class="btn btn-outline-secondary" type="button"
                          @click="getProducts()">Показать
                  </button>
                </div>
              </div>
            </div>
            <div class="row mb-2">
              <div class="col-2 ">
                <label class="col-form-label control-label">
                  Цена (%)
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
                <label class="col-form-label control-label">
                  Скидка-1 (%)
                </label>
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
                <label class="col-form-label control-label">
                  Скидка-2 (%)
                </label>
                <div class=" input-group">
                  <input v-model="multi_d2" type="number" class="form-control">
                  <div class="input-group-append">
                    <button class="btn btn-secondary" @click="setDiscount(2)" type="button">Ok</button>
                  </div>
                </div>
              </div>
              <div class="col-2">
                <label class="col-form-label control-label">Остаток</label>
                <div class=" input-group">
                  <input v-model="stock" type="number" class="form-control">
                  <div class="input-group-append">
                    <button class="btn btn-secondary" @click="setStock()" type="button">Ok</button>
                  </div>
                </div>
              </div>
              <div class="col-4 text-justify mt-1">
                <label class="d-block">&nbsp;</label>
                <button class="btn btn-info" data-toggle="modal" data-target="#add-product-modal">+&nbsp;товар</button>
                &nbsp;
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
                <button class="btn btn-info" data-toggle="modal" data-target="#add-group-modal">+&nbsp;группа</button>
                &nbsp;
                <div class="modal fade" id="add-group-modal" tabindex="-1" role="dialog"
                     aria-labelledby="add-group-modal-lbl"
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
                            <option value="G">Продажа</option>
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
            <div class="row mb-3" v-if="category">
              <div class="col-12" v-if="category.product_type === 'S'">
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
                  <hot-column :settings="btnSettings">
                    <button-renderer hot-renderer></button-renderer>
                  </hot-column>
                </hot-table>
              </div>
              <div class="col-12" v-if="category.product_type === 'G'">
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
                  <hot-column :settings="btnSettings">
                    <button-renderer hot-renderer></button-renderer>
                  </hot-column>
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
                  <option value="G">Продажа</option>
                  <option value="S">Услуга</option>
                </select>
              </div>
              <div class="col-3 form-group">
                <label class="d-block">&nbsp;</label>
                <button class="btn btn-primary" @click="saveGroup(category)">Сохранить группу</button>
              </div>
            </div>
          </div>
          <div id="groups" class="tab-pane">
            <table class="table table-sm">
              <thead>
              <tr>
                <th>#</th>
                <th>Наименование</th>
                <th>Активна</th>
                <th>Тип</th>
                <th>Процент рабочего</th>
                <th>Со скидкой</th>
                <th></th>
              </tr>
              </thead>
              <tbody>
              <tr v-for="(c, i) in categories" :key="c.id">
                <td v-text="i+1"></td>
                <td v-text="c.name"></td>
                <td>
                  <input class="form-check" type="checkbox" v-model="c.is_active">
                </td>
                <td class="form-group">
                  <select v-model="c.product_type" class="form-control form-control-xs">
                    <option value="S">Услуга</option>
                    <option value="G">Продажа</option>
                  </select>
                </td>
                <td class="form-group input-3-digits">
                  <input type="number" v-model="c.percent" class="form-control form-control-xs" size="3">
                </td>
                <td>
                  <input type="checkbox" v-model="c.is_discounted" class="form-check" size="3">
                </td>
                <td class="btn-group-xs nowrap">
                  <button class="btn btn-xs btn-primary" @click="saveGroup(c)">
                    <i class="fa-solid fa-floppy-disk"></i>
                  </button>
                  <button class="btn btn-xs btn-danger" @click="deleteCategory(c)">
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
import NProgress from 'nprogress';
import 'nprogress/nprogress.css';

import {
  registerCellType, // cell types' registering function
  NumericCellType,
  CheckboxCellType,
} from 'handsontable/cellTypes';

import {
  registerPlugin, // plugins' registering function
  UndoRedo,
} from 'handsontable/plugins';
// import Handsontable from "handsontable";

registerCellType(NumericCellType);
registerCellType(CheckboxCellType)
registerPlugin(UndoRedo);

registerAllModules()


const ButtonRenderer = {
  // template: '<div><i style="color: #a9a9a9">Row: {{row}}, column: {{col}},</i> value: {{value}}</div>',
  template: `
    <div class="btn-group-xs">
      <button class="btn btn-xs btn-danger" @click="deleteRow(row)"><i class="fa-solid fa-trash"></i></button>
    </div>`,
  data() {
    return {
      // We'll need to define properties in our data object,
      // corresponding to all of the data being injected from
      // the BaseEditorComponent class, which are:
      // - hotInstance (instance of Handsontable)
      // - row (row index)
      // - col (column index)
      // - prop (column property name)
      // - TD (the HTML cell element)
      // - cellProperties (the cellProperties object for the edited cell)
      hotInstance: null,
      TD: null,
      row: null,
      col: null,
      prop: null,
      value: null,
      cellProperties: {
        readOnly: true
      },
      readOnly: true
    }
  },
  methods: {
    deleteRow(row) {
      this.$parent.$parent.$parent.deleteProductByIndex(row)
    }
  }
};


export default {
  name: 'Products',
  components: {HotColumn, HotTable, ButtonRenderer},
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
      btnSettings: {
        cellProperties: {
          readOnly: true
        }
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
    // Загружаем первый раздел при загрузке страницы
    if (this.categories.length > 0) {
      this.catID = this.categories[0].id
      this.setCategory()
      this.getProducts()
    }
  },
  methods: {

    setChecked(key, options) {

      let idx;
      console.log(options[0].start)
      if (options[0].start.col === 1) {
        idx = 'is_active'
      } else if (options[0].start.col === 2) {
        idx = 'stock_only'
      }

      if (idx !== undefined) {
        for (let c = 0; c < this.products.length; c++) {
          this.products[c][idx] = true
        }
        this.$refs.hotTableComponent.hotInstance.loadData(this.products)
      }
    },
    setUnChecked(key, options) {
      let idx;
      console.log(options[0].start)
      if (options[0].start.col === 1) {
        idx = 'is_active'
      } else if (options[0].start.col === 2) {
        idx = 'stock_only'
      }

      if (idx !== undefined) {
        for (let c = 0; c < this.products.length; c++) {
          this.products[c][idx] = false
        }
        this.$refs.hotTableComponent.hotInstance.loadData(this.products)
      }
    },
    deleteProductByIndex(idx) {
      let self = this
      let product = self.products[idx]
      axios.delete(`/api/product/${product.id}/`).then(function () {
        self.$awn.success('Продукт успешно удален')
        self.getProducts()
      }).catch(function (err) {
        self.$awn.alert(err.data.error)
      })
    },
    deleteCategory(grp) {
      let self = this;
      axios.delete(`/api/group/${grp.id}/edit/`).then(function () {
        self.$awn.success('Группа удалена')
        let n;
        for (let c = 0; c < self.categories.length; c++) {
          if (self.categories[c].id === grp.id) {
            n = c;
            break
          }
        }
        if (n) {
          self.categories.splice(n, 1);
        }
      }).catch(function (err) {
        self.$awn.alert(err.response.data.error)
      })

    },
    setPrice() {
      let pt = this.category.product_type
      let multi = parseFloat(this.newPrice) // теперь это процент, а не абсолютное значение
      this.products.forEach(function (p) {
        if (pt === 'S') {
          p.price2 = Math.round(p.price2 * 2 * multi / 100) / 2
        } else {
          p.price1 = Math.round(p.price1 * 2 * multi / 100) / 2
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
    setStock() {
      let self = this
      this.products.forEach(function (p) {
        console.log(self)
        p.shop_stock = self.stock;
      })
      self.$refs.hotTableComponent.hotInstance.loadData(self.products)

    },
    getProducts() {
      NProgress.start();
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
        NProgress.done();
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
        self.$awn.success('Продукт добавлен')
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
        self.$awn.success('Данные сохранены')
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
          self.$awn.success('Группа сохранена')
        }).catch(function (err) {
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
          // Загружаем продукты сразу при выборе раздела
          this.getProducts()
          return
        }
      }
    },
    saveGroup(grp) {
      let self = this
      axios.post(`/api/group/${grp.id}/edit/`, grp).then(function () {
        axios.get('/api/group/').then(function (resp) {
          self.categories = resp.data
          self.$awn.success('Группа сохранена')
        }).catch(function (err) {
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

<style>
htpml, body {
  overflow: scroll !important;
}

.input-3-digits {
  width: 3rem;
}

.handsontable .btn-group-xs .btn-xs {
  font-size: 0.7rem;
}
</style>
