<template>
  <!-- Нераспределенные заявки/Отгруженные заявки со склада -->
  <div class="container">
    <div class="row" v-if="!newOnly">
      <div class="col-6 input-group">
        <div class="input-group-prepend">
          <span id="" class="input-group-text">Диапазон дат</span>
        </div>
        <input type="date" class="form-control" v-model="dateFrom">
        <input type="date" class="form-control" v-model="dateTo">
        <div class="input-group-append">
          <button class=" btn btn-primary" @click="initData()">Показать</button>
        </div>
      </div>
      <div class="col-1">
        <a class="btn btn-secondary" title="Скачать отчет в Excel"
           :href="`/api/storage-admin/processed/?dateFrom=${dateFrom}&dateTo=${dateTo}&excel=true`">
          <i class="fa fa-download"></i>
        </a>
      </div>
    </div>
    <div class="row">
      <div class="accordion col-12" id="accordionExample">
        <div class="card" v-for="(doc, idx) in documents" :key="doc.id">
          <div class="card-header" data-toggle="collapse"
               :data-target="'#collapse-'+doc.id"
               :aria-expanded="(idx==0)?true:false">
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
                <i class="fas fa-clock"></i> Новая
              </span>
            </h6>
          </div>

          <div :id="'collapse-'+doc.id" class="collapse"
               :class="(idx==0)?'show':''"
               data-parent="#accordionExample">
            <div class="card-body">
              <p class="">
                <button v-if="newOnly"
                        @click="sendToShop(doc)" class="btn btn-sm btn-info">Отгрузить
                </button>
                <button v-if="newOnly"
                        @click="updateQty(doc)" class="btn btn-sm btn-success ml-2">Сохранить изменения
                </button>
              </p>
              <table class="table table-sm table-condensed width-auto">
                <thead>
                <tr>
                  <th>№</th>
                  <th>Группа</th>
                  <th>Артикул</th>
                  <th>Количество</th>
                  <th>Мастер</th>
                  <th>Телефон</th>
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
                  <td>{{ x.user.phone }}</td>

                  <td>
                    <div class="form-group form-group-sm mb-0" v-if="doc">
                      <input type="text" v-model="x.comment" class="form-control form-control-xs">
                    </div>
                  </td>
                  <td>
                    <button class="btn btn-danger btn-sm" @click="confirmDelete(x)">
                      <i class="fa-solid fa-trash"></i>
                    </button>
                    &nbsp;
                    <button class="btn btn-sm btn-success" @click="updateQty(doc)">
                      <i class="far fa-save"></i>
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
const moment = require('moment');

const categories = JSON.parse(document.getElementById('key-types').innerText)
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
let dateFrom = moment().format('YYYY-MM') + '-01'

export default {
  name: 'StorageAdmin',
  components: {},
  props: {
    newOnly: null,
    toStorage: null
  },

  data() {
    return {
      staticRoot: '',
      categories: categories,
      documents: [],
      dateFrom: dateFrom,
      dateTo: moment().format('YYYY-MM-DD'),
      sourceURL: null,
    }
  },
  mounted() {
    this.initData()
  },
  methods: {
    initData() {
      let self = this;
      let url
      let dateFrom = moment(self.dateFrom).format('YYYY-MM-DD')
      let dateTo = moment(self.dateTo).format('YYYY-MM-DD')
      if (self.newOnly) {
        if (!self.toStorage) {
          url = '/api/storage-admin/unprocessed/'
        }
      } else {
        if (!self.toStorage) {
          url = `/api/storage-admin/processed/?dateFrom=${dateFrom}&dateTo=${dateTo}`
        }
      }
      axios.get(url).then(function (resp) {
        resp.data.forEach(function (doc) {
          doc.product_requests.forEach(function (r) {
            r.items.forEach(function (item) {
              item.accepted_qty = 0
            })
          })
        })
        self.documents = resp.data
      }).catch(function (err) {
        console.log(err)
      })
    },
    confirmDelete(item) {
      const productInfo = `Группа: ${item.item.group_name}, Артикул: ${item.item.sku}, Количество: ${item.qty}`
      this.$awn.confirm(
          `Вы уверены, что хотите удалить этот элемент?<br><br>${productInfo}`,
          () => this.delItem(item.id),
          () => {
          }
      )
    },
    delItem(requestItemId) {
      let self = this
      let url = `/api/storage-admin/processed/${requestItemId}`
      axios.delete(url).then(function (resp) {
        self.$awn.success(resp.data.message)
        self.initData() // Обновляем данные после удаления
      }).catch(function (err) {
        self.$awn.warning(err.response.data.message)
      })
    },
    updateQty(doc) {
      let self = this
      let data = {request: doc.id, items: []}
      doc.product_requests.forEach(function (req) {
        req.items.forEach(function (item) {
          data.items.push({id: item.id, qty: item.qty, comment: item.comment})
        })
      })
      axios.put('/api/product-requests-list/', data).then(function () {
        self.$awn.success('Изменения внесены')
      }).catch(function (err) {
        self.$awn.warning(err.response.data.message)
      })
      self.initData()
    },
    sendToShop(doc) {
      let self = this
      axios.post('/api/storage-admin/unprocessed/', doc).then(function (resp) {
        self.initData()
        self.$awn.success(resp.data.message)
      }).catch(function (err) {
        self.$awn.warning(err.response.data.message)
        console.log(err)
      })
    },
    acceptDocument(document) {
      let self = this
      let data = {request: document.id, items: []}
      document.product_requests.forEach(function (req) {
        req.items.forEach(function (item) {
          data.items.push({id: item.id, accepted_qty: item.accepted_qty})
        })
      })
      axios.post('/api/product-requests-list/', data).then(function (resp) {
        console.log(resp.data)
        if (resp.data.result) {
          self.initData()
        }
      }).catch(function (err) {
        console.log(err);
        self.$awn.warning(err.response.data.message)
      })
    },
    formatDate(value) {
      return moment(value).format('DD.MM.YYYY kk:mm:ss')
    },
  },
  computed: {},
}
</script>

<style>
.width-auto {
  width: auto !important;
}

.btn.btn-sm.btn-info .fa.fa-save {
  padding: 0 0.1rem;
}

.status-badge {
  font-size: 0.8rem;
  padding: 0.25rem 0.5rem;
  border-radius: 0.25rem;
  margin-left: 0.5rem;
}

.badge-equiped {
  background-color: #28a745;
  color: white;
}

.badge-accepted {
  background-color: #17a2b8;
  color: white;
}

.badge-new {
  background-color: #6c757d;
  color: white;
}
</style>