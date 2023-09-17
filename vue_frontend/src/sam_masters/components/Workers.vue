<template>
  <div class="container">
    <div class="row">
      <div class="col-12">
        <table class="table table-responsive table-striped w-100">
          <thead class="w-100">
            <tr>
              <th>№</th>
              <th>Сотрудник</th>
              <th>Телефон</th>
              <th>Доступные мастерские</th>
              <th>Активен</th>
            </tr>
          </thead>
          <tbody class="w-100">
            <tr v-for="(u, idx) in workers" :key="u.id">
              <td v-text="idx"></td>
              <td v-text="u.username"></td>
              <td class="form-group">
                <input class="form-control" v-model="u.phone">
              </td>
              <td>
                <button class="btn btn-outline-secondary"
                         data-toggle="modal" :data-target='"#modal-" + u.id'
                >Мастерские ({{u.shops.length}})
                </button>
                <div class="modal fade" :id="'modal-' + u.id" tabindex="-1"
                     role="dialog" aria-labelledby="exampleModalLabel" aria-hidden="true">
                  <div class="modal-dialog" role="document">
                    <div class="modal-content">
                      <div class="modal-header">
                        <h5 class="modal-title" id="exampleModalLabel">Мастерские для {{u.username}}</h5>
                        <button type="button" class="close" data-dismiss="modal" aria-label="Закрыть">
                          <span aria-hidden="true">&times;</span>
                        </button>
                      </div>
                      <div class="modal-body">
                        <div class="form-check form-check-inline"  v-for="s in appShops" :key="s.id">
                          <input class="form-check-input" :value="s.id"
                                 type="checkbox" :id="`cb-${s.id}-${u.id}`" v-model="u.shops">
                            <label class="form-check-label" :for="`cb-${s.id}-${u.id}`"
                                   v-text="s.sort + '-' + s.name"></label>
                        </div>
                      </div>
                      <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-dismiss="modal">Закрыть</button>
                      </div>
                    </div>
                  </div>
                </div>
              </td>
              <td class="">
                <div class="form-check">
                  <input class="form-check-input" v-model="u.is_active" type="checkbox">
                </div>
              </td>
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
// const currentShop = JSON.parse(document.getElementById('current-shop').innerText)
const allShops = JSON.parse(document.getElementById('all-shops').innerText)
let shopsX = {}
let appShops = []
allShops.forEach(function (s) {
  if(s.id >0){
    shopsX[s.id] = s
    appShops.push(s)
  }
})

export default {
  name: 'Workers',
  data() {
    return {
      user: JSON.parse(document.getElementById('userData').innerText),
      workers: [],
      shopsX: shopsX,
      appShops: appShops
    }
  },
  components: {},
  mounted() {
    this.init()
  },
  methods: {
    init() {
      let self = this
      axios.get('/api/workers/').then(function (resp) {
        self.workers = resp.data
      }).catch(function (err) {
        console.log(err)
      })
    },
    save() {
    },
  },
  computed: {
  }
}
</script>

<style scoped>

</style>
