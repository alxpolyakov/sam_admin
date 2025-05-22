<template>
  <div class="container">
    <div class="row">
      <div class="col-2 form-group">
        <input type="date" class="form-control" v-model="dateFrom">
      </div>
      <div class="col-2 form-group">
        <input type="date" class="form-control" v-model="dateTo">
      </div>
      <div class="col-2">
        <button class=" btn btn-primary" @click="initData()">Показать</button>
      </div>
    </div>
    <div class="row">
      <div class="accordion col-6" id="accordionExample">
        <div class="card" v-for="(doc, idx) in documents" :key="doc.id"
        >
          <div class="card-header" data-toggle="collapse"
               :data-target="'#collapse-'+doc.id"
               :aria-expanded="(idx==0)?true:false"
          >
            <h6 class="title">
              {{ doc.id }},&nbsp;№ {{ doc.shop.sort }}, {{ doc.shop.name }} ({{ doc.shop.phone }})
              <!-- Бейдж статуса -->
              <span v-if="doc.is_equipped" class="status-badge badge-equiped">
                <i class="fas fa-truck"></i> Отгружено
              </span>
              <span v-if="doc.accepted_at !== null" class="status-badge badge-accepted">
                <i class="fas fa-check-circle"></i> Приходовано
              </span>
              <span v-else class="status-badge badge-new">
                <i class="fas fa-clock"></i> Необработанная
              </span>
            </h6>
          </div>
          <div :id="'collapse-'+doc.id" class="collapse"
               :class="(idx==0)?'show':''"
               data-parent="#accordionExample">
            <div class="card-body">
              <div class="mb-3">

                <button
                    class="btn btn-sm btn-info"
                    :disabled="doc.accepted_at !== null"
                    @click="acceptDocument(doc)">Приходовать
                </button>
                <button title="Сохранить изменения"
                        @click="saveDocument(doc)"
                        class="btn btn-sm btn-success ml-2">Сохранить изменения
                </button>
                <button class="btn btn-sm btn-warning ml-2" data-toggle="modal"
                        :data-target="'#add-item-modal-'+doc.id">
                  <i class="fa-solid fa-plus"></i> Добавить продукт
                </button>


                <div class="modal fade" :id="'add-item-modal-'+doc.id" tabindex="-1" role="dialog"
                     :aria-labelledby="'add-item-modal-lbl-'+doc.id" aria-hidden="true">
                  <div class="modal-dialog modal-lg" role="document">
                    <div class="modal-content">
                      <div class="modal-header">
                        <h5 class="modal-title" :id="'#add-item-modal-lbl-'+doc.id"
                            v-text="'Добавить продукт в запрос №'+doc.id"></h5>
                        <button type="button" class="close" data-dismiss="modal" aria-label="Close"
                                @click="resetData()">
                          <span aria-hidden="true">&times;</span>
                        </button>
                      </div>
                      <div class="modal-body text-left">
                        <div class="row">
                          <div class="col-10">
                            <label>Артикул</label>
                            <vue-bootstrap-autocomplete
                                :ref="'productSearch'+doc.id"
                                class=""
                                v-model="productsQuery"
                                :ieCloseFix="false"
                                :data="searchedProducts"
                                :serializer="(item) => item.sku"
                                :maxMatches="999"
                                @hit="onProductSelect($event)"
                                placeholder="Введите артикул заготовки"
                                @input="searchProduct">
                              <template slot="suggestion" slot-scope="{ data, htmlText }">
                                <div>
                                  <span class="ml-4" v-html="htmlText"></span>
                                  <small class="ml-4 gray" v-text="data.group_name"></small>
                                </div>
                              </template>
                            </vue-bootstrap-autocomplete>
                          </div>
                          <div class="col-2 form-group">
                            <label>Кол-во</label>
                            <input type="number" step="1" min="1" class="form-control" v-model="qty">
                          </div>
                        </div>
                        <div class="row">
                          <div class="col-12 form-group">
                            <label>Комментарий</label>
                            <input type="text" class="form-control" v-model="comment">
                          </div>
                        </div>
                        <div class="row">
                          <div class="col-12 text-right">
                            <button class="btn btn-primary" @click="addItem(doc.id, idx)">Добавить</button>
                          </div>
                        </div>

                      </div>
                    </div>
                  </div>
                </div>
                &nbsp;

              </div>
              <table class="table table-sm table-condensed table-responsive">
                <thead>
                <tr>
                  <th>№</th>
                  <th>Группа</th>
                  <th>Артикул</th>
                  <th>Заказ</th>
                  <th>Мастер</th>
                  <th>Примечание</th>
                  <th></th>
                </tr>
                </thead>
                <tbody v-for="req in doc.product_requests" :key="req.id">
                <tr v-for="(x, idx) in req.items" :key="x.id">
                  <td>{{ idx + 1 }}</td>
                  <td>{{ x.item.group_name }}</td>
                  <td>{{ x.item.sku }}</td>
                  <td>
                    <div class="form-group form-group-sm mb-0 w-5em">
                      <input type="number" class="form-control form-control-sm"
                             step="1" v-model="x.qty">
                    </div>
                  </td>
                  <td>{{ x.user_name }}</td>
                  <td>
                    <div class="form-group form-group-sm mb-0">
                      <input type="text" v-model="x.comment" class="form-control form-control-sm">
                    </div>
                  </td>
                  <td style="white-space: nowrap;">
                    <button class="btn btn-success btn-sm" title="Сохранить изменения" @click="saveRow(x)">
                      <i class="fa fa-save"></i>
                    </button>
                    &nbsp;
                    <button class="btn btn-danger btn-sm" @click="delItem(x.id)">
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
  </div>
</template>

<script>
import VueBootstrapAutocomplete from '@vue-bootstrap-components/vue-bootstrap-autocomplete';
import {debounce} from 'lodash';

const moment = require('moment');

const categories = JSON.parse(document.getElementById('key-types').innerText)
// const products = JSON.parse(document.getElementById('AllProducts').innerText)
// const productX = {}
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';

export default {
  name: 'ProductRequestReport',
  components: {VueBootstrapAutocomplete},
  props: {
    isAccept: null
  },

  data() {
    return {
      staticRoot: '',
      categories: categories,
      documents: [],
      dateFrom: moment().subtract(1, 'M').format('YYYY-MM-DD'),
      dateTo: moment().format('YYYY-MM-DD'),
      sourceURL: null,
      productsQuery: null,
      selectedProduct: null,
      qty: 0,
      searchedProducts: [],
      comment: ' '
    }
  },
  mounted() {
    this.initData();

  },
  methods: {
    async initData() {
      try {
        const dateFrom = moment(this.dateFrom).format('YYYY-MM-DD');
        const dateTo = moment(this.dateTo).format('YYYY-MM-DD');

        const response = await axios.get(`/api/product-requests-list/?dateFrom=${dateFrom}&dateTo=${dateTo}`);

        if (!response.data || response.data.length === 0) {
          console.warn('Получен пустой ответ от сервера');
          this.documents = [];
          return;
        }

        // Обработка данных
        this.documents = response.data.map(doc => {
          if (doc.product_requests && doc.product_requests.length > 0) {
            doc.product_requests.forEach(req => {
              if (req.items) {
                req.items.forEach(item => {
                  if (doc.can_edit_accepted_qty && item.accepted_qty === null) {
                    item.accepted_qty = 0;
                  }
                });
              }
            });
          }
          return doc;
        });

      } catch (error) {
        console.error('Ошибка при загрузке данных:', error);
        this.$awn.alert('Ошибка при загрузке данных');
      }
    },

    saveRow(row) {
      let url = `/api/product-requests-item/${row.id}`
      let self = this
      axios.put(url, row).then(function () {
        self.initData()
        self.$awn.success('Изменения сохранены')
      }).catch(function (err) {
        console.log(err)
        self.$awn.warning(err.response.data.message)
      })
    },
    saveDocument(doc) {
      let self = this
      console.log(doc)
      let data = {request: doc.id, items: []}
      doc.product_requests.forEach(function (req) {
        req.items.forEach(function (item) {
          data.items.push({id: item.id, qty: item.qty, comment: item.comment, item_id: item.item.id})
        })
      })
      axios.put('/api/product-requests-list/', data).then(function (resp) {
        // console.log(resp.data)
        self.$awn.success('Данные успешно обновлены')
        if (resp.data.result) {
          self.initData()
        }
      }).catch(function (err) {
        console.log(err);
        self.$awn.warning(err.response.data.message)
      })

    },
    searchProduct: debounce(function () {
      let self = this
      if (!self.productsQuery) {
        self.searchedProducts = []
      }
      const url = `/api/product-search/?q=${encodeURI(self.productsQuery)}&area=workspace`
      axios.get(url).then(function (resp) {
        self.searchedProducts = resp.data
      }).catch(function (err) {
        console.log(err);
      })
    }, 0),
    onProductSelect(evt) {
      this.selectedProduct = evt
    },
    acceptDocument(document) {
      let self = this

      // Подготовка данных для подтверждения
      let totalItems = 0;
      let totalQty = 0;

      document.product_requests.forEach(function (req) {
        req.items.forEach(function (item) {
          totalItems++;
          totalQty += item.qty || 0;
        });
      });

      const confirmMessage = `
    <div style="font-size: 16px; line-height: 1.5;">
      <p>Вы уверены, что хотите приходовать товары по заявке №${document.id}?</p>
      <p>Маcтерская: <b>${document.shop.name}</b></p>
      <p>Количество позиций: <b>${totalItems}</b></p>
      <p>Общее количество: <b>${totalQty}</b></p>
    </div>
  `;

      const confirmOptions = {
        labels: {
          confirm: 'Приходовать',
          cancel: 'Отмена'
        },
        modalClass: 'custom-confirm-modal'
      };

      this.$awn.confirm(confirmMessage, () => {
        let data = {request: document.id, items: []}
        document.product_requests.forEach(function (req) {
          req.items.forEach(function (item) {
            data.items.push({id: item.id, accepted_qty: item.qty})
          });
        });

        // Находим документ в массиве и обновляем его статус
        const docIndex = self.documents.findIndex(d => d.id === document.id);
        if (docIndex !== -1) {
          // Создаем новый объект с обновленным полем accepted_at
          const updatedDoc = {
            ...self.documents[docIndex],
            accepted_at: new Date().toISOString() // временная метка
          };

          // Обновляем массив documents реактивным способом
          self.documents.splice(docIndex, 1, updatedDoc);
        }

        axios.post('/api/product-requests-list/', data).then(function (resp) {
          self.$awn.success(resp.data.message)
          if (resp.data.result) {
            // Полностью перезагружаем данные после успешного ответа
            self.initData()
          }
        }).catch(function (err) {
          // В случае ошибки возвращаем предыдущее состояние
          if (docIndex !== -1) {
            self.documents.splice(docIndex, 1, document);
          }
          self.$awn.warning(err.response.data.message)
        });
      }, () => {
        // Обработка отмены - ничего не делаем
        console.log('Действие отменено пользователем');
      }, confirmOptions);
      self.initData()
    },
    delItem(id) {
      if (confirm('Вы уверены, что хотите удалить этот товар?')) {
        let self = this
        axios.delete(`/api/product-requests-list/${id}/`,).then(function (resp) {
          console.log(resp.data)
          self.$awn.success('Позиция успешно удалена')
          self.initData()
        }).catch(function (err) {
          console.log(err)
          self.$awn.warning(err.response.data.message)
        })
      }
    },
    addItem(docID) {
      let self = this
      if (this.qty === 0) {
        self.$awn.warning('Введите положительное число')
        return
      }
      if (this.selectedProduct === null) {
        self.$awn.warning('Укажите продукт')
        return
      }
      let isErr;
      let data = {
        productID: self.selectedProduct.id,
        qty: self.qty,
        comment: self.comment,
      }
      axios.post(`/api/product-request/${docID}/add-item/`, data).then(function (resp) {
        // self.documents[idx].items.push(resp.data)
        if (!resp.data.success) {
          isErr = true
          return
        }
        self.$awn.success('Продукт добавлен')
        self.initData()
      }).catch(function (err) {
        console.log(err)
        isErr = true
        self.$awn.warning(err.response.data.message)
      })
      if (isErr) {
        return;
      }
      this.resetData()
    },
    resetData() {
      this.qty = null
      this.searchedProducts = []
      this.selectedProduct = null
      this.comment = null
      document.querySelector(".modal-backdrop").style.display = "none"
      document.querySelector('.modal.fade.show').style.display = "none"
      document.querySelector('.modal.fade.show').classList.remove("show")
    }
  },
  computed: {},

}
</script>

<style scoped>
.table td, .table th {
  padding-right: 10px;
}

.table input {
  height: 22px;
}

#ordersAccordion {
  display: block;
}


.accordion {
  width: 100%;
  max-width: 1200px;
  min-width: 900px;
}
</style>
