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
              </div>
            </div>

            <!-- Кнопки добавления -->
            <div class="row mb-2">
              <div class="col-12 mt-2">
                <button class="btn btn-info" data-toggle="modal" data-target="#add-product-modal"
                        title="Добавить товар в текущую группу">
                  <i class="fa-solid fa-plus"></i> Добавить товар
                </button>
                <button class="btn btn-info ml-2" data-toggle="modal" data-target="#add-group-modal"
                        title="Создать новую группу продуктов">
                  <i class="fa-solid fa-plus"></i> Добавить группу
                </button>
              </div>
            </div>

            <!-- Групповое редактирование -->
            <div class="row mb-2">
              <div class="col-12">
                <div class="card">
                  <div class="card-header">Групповое редактирование</div>
                  <div class="card-body">
                    <div class="row align-items-center">
                      <!-- Столбец -->
                      <div class="col-md-2">
                        <label class="form-label small">Колонка</label>
                        <select v-model="groupColumn" class="form-control form-control-sm">
                          <option value="price">Цена</option>
                          <option value="discount1">Скидка1</option>
                          <option value="discount2">Скидка2</option>
                          <option value="stock">Остаток</option>
                        </select>
                      </div>

                      <!-- Операция -->
                      <div class="col-md-2">
                        <label class="form-label small">Операция</label>
                        <select v-model="groupOperation" class="form-control form-control-sm">
                          <option value="set" title="Установить указанное значение">Сделать равными</option>
                          <option value="increase" title="Прибавить указанное значение">Увеличить на</option>
                          <option value="decrease" title="Уменьшить на указанное значение">Уменьшить на</option>
                          <option value="percent" title="Процент от указанного значения">Изменить в %</option>
                        </select>
                      </div>

                      <!-- Значение -->
                      <div class="col-md-2">
                        <label class="form-label small">Значение</label>
                        <input v-model="groupValue" type="number" class="form-control form-control-sm"
                               placeholder="Значение">
                      </div>

                      <!-- Кнопки -->
                      <div class="col-md-2">
                        <label class="form-label small d-block invisible">Действия</label>
                        <button class="btn btn-z btn-primary" @click="applyGroupOperation"
                                title="Применить операцию к колонке">
                          <i class="fa-solid fa-check"></i> Применить
                        </button>
                      </div>
                      <div class="col-md-2">
                        <label class="form-label small d-block invisible">Сброс</label>
                        <button class="btn btn-z btn-secondary" @click="resetChanges"
                                title="Сбросить все данные в таблице">
                          <i class="fa-solid fa-rotate-left"></i> Сбросить
                        </button>
                      </div>
                      <div class="col-md-2">
                        <label class="form-label small d-block invisible">Сохранение</label>
                        <button class="btn btn-z btn-success" @click="saveProducts()"
                                title="Сохранить изенения в таблице">
                          <i class="fa-solid fa-floppy-disk"></i> Сохранить БД
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div class="row mb-3" v-if="category">
              <div class="col-12">
                <hot-table
                    :data="products"
                    :settings="settings"
                    ref="hotTableComponent"
                    :rowHeaders="true"
                    :colHeaders="true">

                  <hot-column title="Артикул" data="sku" :renderer="stockRenderer"></hot-column>
                  <hot-column title="Активен" data="is_active" :settings="cbSettings"
                              :renderer="checkboxRenderer"></hot-column>
                  <hot-column title="Складская позиция" :settings="cbSettings" data="stock_only"
                              :renderer="checkboxRenderer"></hot-column>

                  <hot-column title="Цена" :data="category.product_type === 'S' ? 'price2' : 'price1'"
                              :settings="numSettings" :renderer="stockRenderer"></hot-column>
                  <hot-column title="Скидка1" :data="category.product_type === 'S' ? 'price2_d' : 'price1_d'"
                              :settings="numSettings" :renderer="stockRenderer"></hot-column>
                  <hot-column title="Скидка2" :data="category.product_type === 'S' ? 'price2_d2' : 'price1_d2'"
                              :settings="numSettings" :renderer="stockRenderer"></hot-column>

                  <hot-column title="Остаток" data="shop_stock" :renderer="stockRenderer"></hot-column>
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
            <table class="table table-striped table-sm table-responsive">
              <thead>
              <tr>
                <th>#</th>
                <th>Наименование</th>
                <th>Активна</th>
                <th>Тип</th>
                <th>Процент рабочего</th>
                <th>Со скидкой</th>
                <th style="width: 35px; font-size: 16px" title="Бесконечное количество">∞</th>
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
                <td>
                  <input type="checkbox" v-model="c.is_unlimited" class="form-check" size="3">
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

    <!-- Модальное окно добавления товара -->
    <div class="modal fade" id="add-product-modal" tabindex="-1" role="dialog"
         aria-labelledby="add-product-modal-lbl" aria-hidden="true">
      <div class="modal-dialog" role="document">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title" id="add-product-modal-lbl" title="Добавить товар в текущую группу">Добавить
              продукт</h5>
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

    <!-- Модальное окно добавления группы -->
    <div class="modal fade" id="add-group-modal" tabindex="-1" role="dialog"
         aria-labelledby="add-group-modal-lbl" aria-hidden="true">
      <div class="modal-dialog" role="document">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title" id="add-group-modal-lbl" title="Создать новую группу продуктов">Добавить группу</h5>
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
  </div>
</template>

<script>
const categories = JSON.parse(document.getElementById('key-types').innerText)
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
import '@trevoreyre/autocomplete-vue/dist/style.css'

import {HotTable, HotColumn} from '@handsontable/vue';
import {registerAllModules} from 'handsontable/registry';
import 'handsontable/dist/handsontable.full.css';
import NProgress from 'nprogress';
import 'nprogress/nprogress.css';
import Handsontable from 'handsontable';

import {
  registerCellType,
  NumericCellType,
  CheckboxCellType,
} from 'handsontable/cellTypes';

import {
  registerPlugin,
  UndoRedo,
} from 'handsontable/plugins';

registerCellType(NumericCellType);
registerCellType(CheckboxCellType)
registerPlugin(UndoRedo);
registerAllModules()

const ButtonRenderer = {
  template: `
    <div class="btn-group-xs">
      <button class="btn btn-xs btn-danger" @click="deleteRow(row)"><i class="fa-solid fa-trash"></i></button>
    </div>`,
  data() {
    return {
      hotInstance: null,
      groupValue: 100,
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
      groupOperation: 'set',
      groupColumn: 'price',
      groupValue: 0,
      originalProductsData: null,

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
      staticRoot: '',
      categories: categories,
      products: [],
      category: null,
      catID: null,
      settings: {
        height: 'auto',
        manualColumnResize: true,
        rowHeights: 25,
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
      },
      cbSettings: {
        type: 'checkbox',
        // Добавим это для правильного отображения чекбоксов
        renderer: this.checkboxRenderer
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
        },
        renderer: this.stockRenderer
      }
    }
  },
  mounted() {
    if (this.categories.length > 0) {
      this.catID = this.categories[0].id
      this.setCategory()
    }
  },
  methods: {
    // Общий рендерер для текстовых и числовых ячеек
    stockRenderer(instance, td, row, col, prop, value) {
      // Вызываем соответствующий стандартный рендерер
      if (prop === 'is_active' || prop === 'stock_only') {
        Handsontable.renderers.CheckboxRenderer.apply(this, arguments);
      } else if (typeof value === 'number') {
        Handsontable.renderers.NumericRenderer.apply(this, arguments);
      } else {
        Handsontable.renderers.TextRenderer.apply(this, arguments);
      }

      // Устанавливаем фон если stock_only = true
      const rowData = this.products[row];
      if (rowData && rowData.stock_only) {
        td.style.backgroundColor = '#e6ffe6';
      }
    },
    // Специальный рендерер для чекбоксов, чтобы сохранить их функциональность
    checkboxRenderer(instance, td, row) {
      // Вызываем стандартный рендерер чекбоксов
      Handsontable.renderers.CheckboxRenderer.apply(this, arguments);

      // Устанавливаем фон если stock_only = true
      const rowData = this.products[row];
      if (rowData && rowData.stock_only) {
        td.style.backgroundColor = '#e6ffe6';
      }
    },
    resetChanges() {
      if (this.originalProductsData) {
        this.products = JSON.parse(JSON.stringify(this.originalProductsData));
        this.$refs.hotTableComponent.hotInstance.loadData(this.products);
        this.$awn.success('Изменения сброшены');
      } else {
        this.$awn.warning('Нет данных для сброса');
      }
    },

    applyGroupOperation() {
      if (!this.products || this.products.length === 0) {
        this.$awn.warning('Нет данных для редактирования');
        return;
      }

      const value = parseFloat(this.groupValue) || 0; // По умолчанию 100%
      const column = this.groupColumn;
      const operation = this.groupOperation;

      this.products.forEach(product => {
        let currentValue, fieldName;

        // Определяем поле для редактирования в зависимости от типа продукта
        if (this.category.product_type === 'S') {
          if (column === 'price') fieldName = 'price2';
          else if (column === 'discount1') fieldName = 'price2_d';
          else if (column === 'discount2') fieldName = 'price2_d2';
          else if (column === 'stock') fieldName = 'shop_stock';
        } else {
          if (column === 'price') fieldName = 'price1';
          else if (column === 'discount1') fieldName = 'price1_d';
          else if (column === 'discount2') fieldName = 'price1_d2';
          else if (column === 'stock') fieldName = 'shop_stock';
        }

        currentValue = parseFloat(product[fieldName]) || 0;

        // Объявляем переменные, которые могут понадобиться в case блоках
        let newValue;
        let multiplier;

        switch (operation) {
          case 'set': {
            product[fieldName] = column === 'stock' ? Math.round(value) : value;
            break;
          }
          case 'increase': {
            if (column === 'stock') {
              product[fieldName] = Math.round(currentValue + value);
            } else {
              product[fieldName] = currentValue + value;
              // Округляем до 0.5 для цен и скидок
              if (['price', 'discount1', 'discount2'].includes(column)) {
                product[fieldName] = Math.round(product[fieldName] * 2) / 2;
              }
            }
            break;
          }
          case 'decrease': {
            if (column === 'stock') {
              product[fieldName] = Math.max(0, Math.round(currentValue - value));
            } else {
              product[fieldName] = Math.max(0, currentValue - value);
              // Округляем до 0.5 для цен и скидок
              if (['price', 'discount1', 'discount2'].includes(column)) {
                product[fieldName] = Math.round(product[fieldName] * 2) / 2;
              }
            }
            break;
          }
          case 'percent': {
            if (value === 100) break; // Если 100%, ничего не меняем

            multiplier = value / 100;

            if (column === 'stock') {
              newValue = currentValue * multiplier;
              product[fieldName] = Math.round(newValue);
            } else {
              newValue = currentValue * multiplier;
              // Округляем до 0.5 для цен и скидок
              product[fieldName] = Math.round(newValue * 2) / 2;
            }
            break;
          }
          default:
            break;
        }
      });

      this.$refs.hotTableComponent.hotInstance.loadData(this.products);
      this.$awn.success('Изменения применены');
    },
    setChecked(key, options) {
      let idx;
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
      let self = this;
      let product = self.products[idx];

      this.$awn.confirm('Вы действительно хотите удалить продукт?', async () => {
        try {
          await axios.delete(`/api/product/${product.id}/`);
          self.$awn.success('Продукт успешно удален');
          self.getProducts(); // Обновляем список продуктов
        } catch (err) {
          self.$awn.warning(err.response?.data?.message || 'Для данного продукта(услуги) оформлены продажи');
        }
      });
    },

    deleteCategory(grp) {
      let self = this;
      this.$awn.confirm('Вы действительно хотите удалить группу?', async () => {
        try {
          await axios.delete(`/api/group/${grp.id}/edit/`);

          // Обновляем список групп
          const response = await axios.get('/api/group/');
          self.categories = response.data;

          self.$awn.success('Группа удалена');

          // Обрабатываем случай, если удалили текущую выбранную группу
          if (self.catID === grp.id) {
            if (self.categories.length > 0) {
              self.catID = self.categories[0].id;
              self.setCategory();
            } else {
              self.catID = null;
              self.category = null;
              self.products = [];
            }
          }
        } catch (err) {
          self.$awn.alert(err.response?.data?.error || 'Не удалось удалить группу');
        }
      });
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
        self.originalProductsData = JSON.parse(JSON.stringify(resp.data));
        NProgress.done();
        self.$refs.hotTableComponent.hotInstance.loadData(self.products)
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
      let self = this;
      axios.put('/api/group/add/', self.newGroup).then(function () {
        self.$awn.success('Группа сохранена');

        // Закрываем модальное окно
        const modalBackdrop = document.querySelector(".modal-backdrop");
        const addGroupModal = document.getElementById("add-group-modal");

        if (modalBackdrop) modalBackdrop.style.display = "none";
        if (addGroupModal) {
          addGroupModal.style.display = "none";
          addGroupModal.classList.remove("show");
        }

        // Очищаем форму
        self.newGroup = {
          name: null,
          percent: 0,
          product_type: null,
        };

        // Обновляем список групп
        return axios.get('/api/group/');
      }).then(function (resp) {
        self.categories = resp.data;

        // Если это первая добавленная группа, выбираем ее
        if (self.categories.length === 1) {
          self.catID = self.categories[0].id;
          self.setCategory();
        }
      }).catch(function (err) {
        self.$awn.alert(err.response?.data?.error || 'Ошибка при добавлении группы');
        console.error(err);
      });
    },

    setCategory() {
      this.newProduct.group = this.catID
      for (let c = 0; c < this.categories.length; c++) {
        if (this.categories[c].id === this.catID) {
          this.category = this.categories[c];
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
.input-3-digits {
  width: 3rem;
}

.ht_master .wtHolder {
  overflow: hidden !important;
}

.handsontable .btn-group-xs .btn-xs {
  font-size: 0.7rem;
}

.btn-sm {
  padding: 0.25rem 0.5rem;
  font-size: 0.875rem;
  line-height: 1.5;
  border-radius: 0.2rem;
}

.btn-group-xs .btn-xs {
  padding: 0.1rem 0.25rem;
  font-size: 0.7rem;
  line-height: 1.2;
}
</style>