<template>
  <div class="container-fluid">
    <div class="row">
      <div class="">
        <div class="nav-container">
          <ul class="nav nav-tabs">
            <li class="nav-item badge">
              <a class="nav-link active" data-toggle="tab" href="#workers">Сотрудники</a>
            </li>
            <li class="nav-item badge">
              <a class="nav-link" data-toggle="tab" href="#positions">Должности</a>
            </li>
            <li class="nav-item badge">
              <a class="nav-link" data-toggle="tab" href="#qwe">Города</a>
            </li>
          </ul>
        </div>
        <div class="tab-content mt-1">
          <div id="workers" role="tabpanel" class="tab-pane active">
            <div class="list-group list-group-horizontal-sm">
              <div class="list-group-item p-1 ml-3">
                <button class="btn btn-info btn-z" @click="showAddWorkerModal">
                  +&nbsp;Добавить сотрудника
                </button>
              </div>
              <div class="d-inline-flex">
                <div class="list-group-item p-1 ml-3">
                  <div class="btn-group btn-group-toggle" data-toggle="buttons">
                    <label class="btn btn-outline-info btn-z" @click="minskOrRegion = '1'" for="minskOrRegion1">
                      Минск
                      <input type="radio"
                             v-model="minskOrRegion"
                             value="1"
                             id="minskOrRegion1"
                             name="minskOrRegion">
                    </label>
                    <label class="btn btn-outline-info btn-z" @click="minskOrRegion = '0'" for="minskOrRegion2">
                      Регионы
                      <input type="radio"
                             v-model="minskOrRegion"
                             value="0"
                             id="minskOrRegion2"
                             name="minskOrRegion">
                    </label>
                    <label class="btn btn-outline-info btn-z" @click="minskOrRegion = null" for="minskOrRegionAll">
                      Все
                      <input type="radio"
                             v-model="minskOrRegion"
                             :value="null"
                             id="minskOrRegionAll"
                             name="minskOrRegion">
                    </label>
                  </div>
                </div>

                <div class="list-group-item p-1 ml-3">
                  <select v-model="filterState"
                          name="filterstate"
                          class="btn-info btn btn-z"
                          style="height: 25px;"
                          @change="init()">
                    <option value="0">Все</option>
                    <option value="1">Активные</option>
                    <option value="2">Неактивные</option>
                  </select>
                </div>
              </div>

              <div class="list-group-item p-1 ml-3">
                <button class="btn btn-info btn-z" @click="saveAllChanges">
                  <i class="fa-solid fa-floppy-disk"></i>&nbsp;Сохранить все изменения
                </button>
              </div>
            </div>

            <!-- start Модальное окно мастерских -->
            <div class="modal fade" :class="{ show: isShopsModalVisible }"
                 :style="isShopsModalVisible ? 'display: block;' : 'display: none;'"
                 tabindex="-1"
                 role="dialog"
                 aria-labelledby="shopsModalLabel"
                 aria-hidden="true"
                 id="modal_shops"
                 @click.self="closeShopsModal">

              <div class="modal-dialog modal-xl" role="document">
                <div class="modal-content">
                  <div class="modal-header">
                    <h5 class="modal-title" id="shopsModalLabel">
                      [{{
                        selectedWorker && selectedWorker.shops && Array.isArray(selectedWorker.shops) ? selectedWorker.shops.length : 0
                      }}]
                      Мастерские для {{ selectedWorker ? selectedWorker.username : '' }}
                    </h5>
                    <button type="button" class="close" @click="closeShopsModal" aria-label="Закрыть">
                      <span aria-hidden="true">&times;</span>
                    </button>
                  </div>
                  <div class="modal-body" v-if="selectedWorker">
                    <div class="row">
                      <div class="col-12 d-inline-flex mb-2">
                        <button class="btn btn-sm btn-outline-secondary" @click="checkShops(selectedWorker, 0)">
                          Все
                        </button>
                        &nbsp;
                        <button class="btn btn-sm btn-outline-secondary" @click="checkShops(selectedWorker, 1)">
                          Все активные города
                        </button>
                        &nbsp;
                        <button class="btn btn-sm btn-outline-secondary" @click="checkShops(selectedWorker, -1)">
                          Сброс
                        </button> &nbsp;
                        <button class="btn btn-sm btn-primary"
                                @click="saveWorker(selectedWorker); closeShopsModal();">
                          Сохранить
                        </button>
                      </div>
                    </div>
                    <div class="row">
                      <div class="col-12">
                        <!-- Проверка на наличие выбранного города -->
                        <div v-if="!selectedWorker.city">
                          <p class="text-danger badge-warning mt-5 text-center font-weight-bold"
                             style="font-size: 15px">Город не выбран</p>
                        </div>
                        <div v-else>
                          <div class="form-check" v-for="s in filteredShopsByCity(selectedWorker)" :key="s.id">
                            <input class="form-check-input" :value="s.id"
                                   type="checkbox" :id="`cb-${s.id}-${selectedWorker.id}`"
                                   v-model="selectedWorker.shops">
                            <label class="form-check-label" :for="`cb-${s.id}-${selectedWorker.id}`"
                                   v-text="s.sort + '-' + s.name"></label>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div class="modal-backdrop fade" :class="{ show: isShopsModalVisible }" v-if="isShopsModalVisible"></div>
            <!-- end Модальное окно мастерских -->

            <!-- start Модальное окно для добавления сотрудника -->
            <div class="modal fade"
                 :class="{show: isAddWorkerModalVisible}"
                 :style="isAddWorkerModalVisible ? 'display: block;' : 'display: none;'"
                 tabindex="-1"
                 role="dialog"
                 @click.self="closeModal">

              <div class="modal-dialog" role="document">
                <div class="modal-content">
                  <div class="modal-header">
                    <h5 class="modal-title">Добавить сотрудника</h5>
                    <button type="button" class="close" @click="closeModal">
                      <span aria-hidden="true">×</span>
                    </button>
                  </div>
                  <div class="modal-body">
                    <div class="form-group">
                      <label for="fullname_modal">ФИО</label>
                      <input type="text"
                             name="fullname_modal"
                             id="fullname_modal"
                             class="form-control"
                             v-model="newUser.username"
                             placeholder="Введите ФИО"/>
                    </div>
                    <div class="form-group ">
                      <label for="phone_modal">Телефон</label>
                      <input type="text"
                             autocomplete="off"
                             name="phone_modal"
                             id="phone_modal"
                             class="form-control"
                             v-model="newUser.phone"
                             placeholder="Введите телефон"/>
                    </div>
                    <div class="form-group">
                      <label for="city_modal">Город</label>
                      <select class="form-control"
                              name="city_modal"
                              id="city_modal"
                              v-model="newUser.city">
                        <option v-for="city in cities" :key="city.id" :value="city.id">{{ city.name }}</option>
                      </select>
                    </div>
                  </div>
                  <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" @click="closeModal">Закрыть</button>
                    <button type="button" class="btn btn-primary" @click="addUser">Добавить</button>
                  </div>
                </div>
              </div>
            </div>
            <div class="modal-backdrop fade" :class="{show: isAddWorkerModalVisible}"
                 v-if="isAddWorkerModalVisible"></div>
            <!-- end Модальное окно для добавления сотрудника -->
            <div class="tbl-scroll table-responsive">
              <table class="table table-sm mt-2" id="main_table">
                <thead>
                <tr>
                  <th>№</th>
                  <th>Сотрудник</th>
                  <th>Должность</th>
                  <th>Город</th>
                  <th>Телефон</th>
                  <th>Доступные мастерские</th>
                  <th>Активен</th>
                  <th>Очистка сессий</th>
                  <th>Табель</th>
                  <th></th>
                </tr>
                </thead>
                <tbody class="">
                <tr v-for="(u, idx) in workers" :key="u.id" :data-user-id="u.id">
                  <td>{{ idx + 1 }}</td>
                  <td style="width: 250px; min-width: 180px" data-field="username">
                    <input class="form-control input-small input-wide input-sm"
                           autocomplete="off"
                           name="username"
                           v-model="u.username"
                           style="width: 100%">
                  </td>
                  <td class="form-group" style="width: 150px; min-width: 150px" data-field="position">
                    <select class="form-control input-small input-sm"
                            autocomplete="off"
                            name="position"
                            v-model="u.position"
                            style="width: 100%">
                      <option :value="null" class="badge"></option>
                      <option v-for="p in positions" :key="p.id" :value="p.id" v-text="p.name"></option>
                    </select>
                  </td>
                  <td class="form-group" style="width: 140px; min-width: 140px" data-field="city">
                    <select class="form-control input-small input-sm"
                            v-model.trim="u.city"
                            autocomplete="off"
                            name="city"
                            style="width: 100%">
                      <option></option>
                      <option v-for="c in cities" :key="c.id" :value="c.id" v-text="c.name"></option>
                    </select>
                  </td>

                  <td class="form-group" style="min-width: 110px; width: 110px" data-field="phone">
                    <input class="form-control input-small input-phone input-sm"
                           name="phone"
                           v-model="u.phone"
                           autocomplete="off"
                           style="width: 100%">
                  </td>
                  <td style="min-width: 120px;">
                    <button class="btn btn-outline-secondary btn-sm text-left text-nowrap"
                            style="width: 100%; font-size: 0.8rem;"
                            @click="openShopsModal(u)">
                      Мастерские ({{ u && u.shops && Array.isArray(u.shops) ? u.shops.length : 0 }})
                    </button>

                  </td>
                  <td class="" data-field="is_active">
                    <div class="form-check">
                      <input class=""
                             name="is_active"
                             size="3"
                             autocomplete="off"
                             v-model="u.is_active"
                             type="checkbox">
                    </div>
                  </td>
                  <td class="" data-field="clear_sessions">
                    <div class="form-check">
                      <input class=""
                             name="clear_sessions"
                             size="3"
                             autocomplete="off"
                             v-model="u.clear_sessions"
                             type="checkbox">
                    </div>
                  </td>
                  <td class="" data-field="show_report">
                    <div class="form-check">
                      <input class=""
                             size="3"
                             autocomplete="off"
                             v-model="u.show_report"
                             name="show_report"
                             type="checkbox">
                    </div>
                  </td>
                  <td class="">
                    <div class="d-flex align-items-center">
                      <button class="btn btn-sm btn-primary" @click="saveWorker(u)" title="Сохранить">
                        <i class="fa-solid fa-floppy-disk"></i>
                      </button>
                      <!-- button class="btn btn-sm btn-danger ml-2px" @click="deleteWorker(u)" title="Удалить">
                        <i class="fa-solid fa-trash"></i>
                      </button -->
                    </div>
                  </td>

                </tr>
                </tbody>
              </table>
            </div>
          </div>

          <div id="positions" role="tabpanel" class="tab-pane">
            <div class="row">


            </div>
            <div class="list-group list-group-horizontal-sm">
              <div class="list-group-item p-1 ml-3 mb-2">
                <button data-toggle="modal" data-target="#add-position-modal" class="btn btn-info btn-z"
                        @click="addPosition">
                  +&nbsp;Добавить должность
                </button>
              </div>
            </div>


            <div class="row">
              <div class="col-12">
                <table class="table table-sm table-responsive">
                  <thead>
                  <tr>
                    <th>№</th>
                    <th>Наименование</th>
                    <th></th>
                  </tr>
                  </thead>
                  <tbody>
                  <tr v-for="(p, i) in positions" :key="p.id">
                    <td v-text="i+1"></td>
                    <td class="form-group">
                      <input type="text"
                             autocomplete="off"
                             name="name"
                             v-model="p.name"
                             class="form-control input-small">
                    </td>
                    <td class="btn-group-xs nowrap">
                      <div class="d-flex align-items-center">

                        <button class="btn btn-sm btn-primary" @click="savePosition(p)">
                          <i class="fa-solid fa-floppy-disk"></i>
                        </button>
                        <button class="btn btn-sm btn-danger ml-2px" @click="deletePosition(p)">
                          <i class="fa-solid fa-trash"></i>
                        </button>
                      </div>
                    </td>
                  </tr>
                  </tbody>
                </table>

              </div>
            </div>
          </div>
          <div id="qwe" class="tab-pane">
            <div class="list-group list-group-horizontal-sm">
              <div class="list-group-item p-1 ml-3 mb-2">
                <button class="btn btn-info btn-z" @click="addCity">
                  +&nbsp;Добавить город
                </button>
              </div>
              <div class="list-group-item p-1 ml-3 mb-2">
                <button class="btn btn-info btn-z" @click="saveAllCities">
                  <i class="fa-solid fa-floppy-disk"></i>&nbsp;Сохранить все изменения
                </button>
              </div>
            </div>
            <div class="row">
              <div class="col-12">
                <table class="table table-sm table-responsive">
                  <thead>
                  <tr>
                    <th>№</th>
                    <th>Наименование</th>
                    <th>Порядок</th>
                    <th>Столица</th>
                    <th></th>
                  </tr>
                  </thead>
                  <tbody>
                  <tr v-for="(c, i) in cities" :key="c.id">
                    <td v-text="i+1"></td>
                    <td class="form-group">
                      <input type="text" v-model="c.name"
                             autocomplete="off"
                             name="name"
                             class="form-control input-small">
                    </td>
                    <td class="form-group" style="width: 50px">
                      <input type="number"
                             autocomplete="off"
                             v-model="c.ordering"
                             name="ordering"
                             class="form-control input-small">
                    </td>

                    <td class="form-group" style="width: 30px">
                      <input
                          type="checkbox"
                          autocomplete="off"
                          v-model="c.is_capital"
                          name="is_capital">
                    </td>

                    <td class="btn-group-xs nowrap">
                      <div class="d-flex align-items-center">
                        <button class="btn btn-sm btn-primary me-2" @click="saveCity(c)">
                          <i class="fa-solid fa-floppy-disk"></i>
                        </button>
                        <button class="btn btn-sm btn-danger ml-2px" @click="deleteCity(c)">
                          <i class="fa-solid fa-trash"></i>
                        </button>
                      </div>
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

  </div>

</template>

<script>
import NProgress from 'nprogress';
import 'nprogress/nprogress.css';

// const products = JSON.parse(document.getElementById('AllProducts').innerText)
// const productX = {}
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
// const currentShop = JSON.parse(document.getElementById('current-shop').innerText)
const allShops = JSON.parse(document.getElementById('all-shops').innerText)
let shopsX = {}
let appShops = []
let isLoading = false; // Флаг загрузки
allShops.forEach(function (s) {
  if (s.id > 0) {
    shopsX[s.id] = s
    appShops.push(s)
  }
})

let cities = JSON.parse(document.getElementById('cities').innerText)
cities.forEach(function (c) {
  if (c.id !== 1) {
    c.active = false;
  }
})

export default {
  name: 'Workers',
  data() {
    return {
      isAddWorkerModalVisible: false,
      user: JSON.parse(document.getElementById('userData').innerText),
      workers: [],
      originalWorkers: [],
      is_capital: true,
      shopsX: shopsX,
      appShops: appShops,
      cities: cities,
      originalCities: [],
      isShopsModalVisible: false,
      selectedWorker: null,
      newUser: {
        username: '',
        phone: '',
        city: null,
      },
      filterState: 0,
      minskOrRegion: '1',
      positions: [],
      originalPositions: [],
      newPosition: {
        name: null
      },
      newCity: {
        ordering: 0,
        name: null
      },

    }
  },
  components: {},
  mounted() {
    window.addEventListener('beforeunload', this.handleBeforeUnload);
    this.init();
  },
  beforeDestroy() {
    window.removeEventListener('beforeunload', this.handleBeforeUnload);
  },
  watch: {
    minskOrRegion() {
      this.init(); // просто вызываем init при любом изменении
    },
    filterState() {
      this.init(); // также перезагружаем данные при изменении фильтра состояния
    }
  },
  methods: {

    async init() {
      if (isLoading) return;
      isLoading = true;
      NProgress.start();
      try {
        let url = `/api/workers/?task=edit&state=${this.filterState}`;
        console.log(this.minskOrRegion)
        // Добавляем параметр is_capital только если minskOrRegion не null
        if (this.minskOrRegion !== null) {
          url += `&is_capital=${this.minskOrRegion === '1'}`;
        }

        const [workersResponse, positionsResponse, citiesResponse] = await Promise.all([
          axios.get(url),
          axios.get('/api/position/'),
          axios.get('/api/city/'),
        ]);
        this.workers = workersResponse.data;
        this.originalWorkers = JSON.parse(JSON.stringify(workersResponse.data));
        this.positions = positionsResponse.data;
        this.originalPositions = JSON.parse(JSON.stringify(positionsResponse.data));
        this.cities = citiesResponse.data;
        this.originalCities = JSON.parse(JSON.stringify(citiesResponse.data));
      } catch (err) {
        console.log(err);
        this.$awn.alert('Ошибка при загрузке данных');
      } finally {
        NProgress.done();
        isLoading = false;
      }
    },

    openShopsModal(worker) {
      this.selectedWorker = worker;
      this.isShopsModalVisible = true;
      document.body.classList.add('modal-open');
    },
    closeShopsModal() {
      this.isShopsModalVisible = false;
      document.body.classList.remove('modal-open');
    },

    hasEntityChanged(entity, originalEntities) {
      if (!originalEntities || !Array.isArray(originalEntities)) {
        console.error('originalEntities не инициализирован или не является массивом');
        return false;
      }
      const originalEntity = originalEntities.find(e => e.id === entity.id);
      return JSON.stringify(entity) !== JSON.stringify(originalEntity);
    },

    hasUnsavedChanges() {
      const hasChangedWorkers = this.workers.some(worker => {
        const changed = this.hasEntityChanged(worker, this.originalWorkers);
        if (changed) console.log('Изменен сотрудник:', worker.username);
        return changed;
      });

      const hasChangedPositions = this.positions.some(position => {
        const changed = this.hasEntityChanged(position, this.originalPositions);
        if (changed) console.log('Изменена должность:', position.name);
        return changed;
      });

      const hasChangedCities = this.cities.some(city => {
        const changed = this.hasEntityChanged(city, this.originalCities);
        if (changed) console.log('Изменен город:', city.name);
        return changed;
      });

      return hasChangedWorkers || hasChangedPositions || hasChangedCities;
    },

    handleBeforeUnload(event) {
      if (this.hasUnsavedChanges()) {
        event.preventDefault();
        event.returnValue = 'Вы не нажали кнопку "Сохранить". Изменения будут утеряны.';
      }
    },

    async saveAllChanges() {
      const changedWorkers = this.workers.filter(worker =>
          this.hasEntityChanged(worker, this.originalWorkers)
      );

      if (changedWorkers.length === 0) {
        this.$awn.info('Нет изменений для сохранения');
        return false;
      }
      await this.saveWorker(changedWorkers)
    },

    async getCities() {
      let self = this
      await axios.get('/api/city/').then(function (resp) {
        self.cities = resp.data
        self.originalCities = JSON.parse(JSON.stringify(resp.data));
      }).catch(function (err) {
        console.log(err)
      })
    },

    addCity() {
      let self = this;

      // Запрос названия города
      const cityName = prompt("Введите название города:");
      if (!cityName) {
        return;
      }

      let cityOrdering;
      // eslint-disable-next-line no-constant-condition
      while (true) {
        cityOrdering = prompt("Введите значение сортировки (целое положительное или отрицательное число):");

        if (cityOrdering === null || cityOrdering.trim() === "") {
          cityOrdering = "0";
          break;
        }
        if (/^-?\d+$/.test(cityOrdering)) {
          break;
        } else {
          alert("Некорректное значение сортировки. Введите целое число (например, 5 или -3).");
        }
      }

      self.newCity = {
        name: cityName,
        ordering: parseInt(cityOrdering), // Преобразуем строку в число
      };

      axios.put('/api/city/', self.newCity)
          .then(function () {
            self.$awn.success(`Город ${cityName} создан`);
            self.getCities();
            self.newCity = {name: null, ordering: 0};
          })
          .catch(function (err) {
            console.log(err);
            self.$awn.alert(`Ошибка при создании города ${cityName}`);
          });
    },

    async saveAllCities() {
      const changedCities = this.cities.filter(city =>
          this.hasEntityChanged(city, this.originalCities)
      );

      if (changedCities.length === 0) {
        this.$awn.info('Нет изменений для сохранения');
        return;
      }

      try {
        await axios.post('/api/city/', changedCities);
        this.$awn.success('Все изменения сохранены');
        this.originalCities = JSON.parse(JSON.stringify(this.cities));
      } catch (err) {
        console.error(err);
        this.$awn.alert('Ошибка при сохранении изменений');
      }
    },

    saveCity(city) {
      if (!this.hasEntityChanged(city, this.originalCities)) {
        this.$awn.info('Нет изменений для сохранения');
        return;
      }
      let self = this;
      axios.post(`/api/city/`, city)
          .then(() => {
            // Обновляем исходные данные для этого города
            let index = self.originalCities.findIndex(c => c.id === city.id);
            if (index !== -1) {
              self.originalCities[index] = JSON.parse(JSON.stringify(city));
            }
            self.$awn.success(`Город ${city.name} успешно сохранен`);
          })
          .catch((err) => {
            console.error(err);
            self.$awn.alert('Ошибка при сохранении города');
          });
    },

    deleteCity(c) {
      let self = this;
      const isConfirmed1 = confirm(`Вы собираетесь удалить город "${c.name}". Это действие нельзя будет отменить.`);
      if (isConfirmed1) {
        const isConfirmed2 = confirm(`Вы уверены, что хотите удалить город "${c.name}"?`);
        if (isConfirmed2) {
          axios.delete(`/api/city/${c.id}`)
              .then(function () {
                self.getCities();
                self.$awn.success(`Город ${c.name} удален`);
              })
              .catch(function (err) {
                console.log(err);
                self.$awn.alert(`Ошибка при удалении города`);
              });
        }
      }
    },

    async getPositions() {
      let self = this;
      try {
        const positionsResponse = await axios.get('/api/position/');
        self.positions = positionsResponse.data;
        self.originalPositions = JSON.parse(JSON.stringify(positionsResponse.data));
      } catch (err) {
        console.log(err);
        self.$awn.alert(err);
      }
    },

    async saveWorker(worker) {
      console.log("Данные для сохранения:", worker);
      if (!this.hasEntityChanged(worker, this.originalWorkers)) {

        this.$awn.info('Нет изменений для сохранения');
        return;
      }
      const workersArray = Array.isArray(worker) ? worker : [worker];
      let self = this;
      await axios.post(`/api/workers/update/`, worker)
          .then(function (resp) {
            console.log(resp.data);
            if (resp.status >= 200 && resp.status < 300) {
              // Обновляем исходные данные для этой записи
              let index = self.originalWorkers.findIndex(w => w.id === worker.id);
              if (index !== -1) {
                self.originalWorkers[index] = JSON.parse(JSON.stringify(worker));
              }
              if (workersArray.length === 1) {
                self.$awn.success(`Мастер ${workersArray[0].username} обновлен`);
              } else {
                self.$awn.success(`Все мастера обновлены.`);
              }
              self.init()
            }
          })
          .catch(function (err) {
            console.log(err);
            if (err.response && err.response.data) {
              const errors = err.response.data;
              const username = workersArray[0].username
              if (errors.error && errors.error.includes("Ошибка валидации данных пользователя")) {
                const errorMessage = errors.error;
                const userIdMatch = errorMessage.match(/пользователя (\d+):/);
                const fieldMatch = errorMessage.match(/'(\w+)':/);
                if (userIdMatch && fieldMatch) {
                  const userId = parseInt(userIdMatch[1], 10);
                  const field = fieldMatch[1];
                  self.highlightErrorCell(userId, field);
                }
              }
              const errorMessages = Object.values(errors).flat().join(', ');
              self.$awn.warning(username + '. ' + errorMessages);
            } else {
              self.$awn.alert('Произошла ошибка при сохранении мастера.');
            }
          });
    },

    deleteWorker(worker) {
      let self = this;
      const isConfirmed1 = confirm(`Вы собираетесь удалить мастера "${worker.username}". Это действие нельзя будет отменить.`);
      if (isConfirmed1) {
        const isConfirmed2 = confirm(`Вы уверены, что хотите удалить мастера "${worker.username}"?`);
        if (isConfirmed2) {
          axios.delete(`/api/workers/${worker.id}/delete/`).then(function () {
            self.init();
            self.$awn.success(`Мастер "${worker.username}" удален`);
          }).catch(function (err) {
            console.log(err);
            self.$awn.warning(`Ошибка при удалении мастера ${worker.username}, ${err.response.data.message}`);
          });
        }
      }
    },

    // Метод для подсветки ячейки с ошибкой
    highlightErrorCell(userId, field) {
      const row = document.querySelector(`tr[data-user-id="${userId}"]`);
      if (row) {
        const cell = row.querySelector(`td[data-field="${field}"]`);
        if (cell) {
          cell.classList.add('error-cell');
          setTimeout(() => {
            cell.classList.remove('error-cell');
          }, 8000);
        }
      }
    },

    showAddWorkerModal() {
      this.isAddWorkerModalVisible = true;
      document.body.classList.add('modal-open');
    },

    closeModal() {
      this.isAddWorkerModalVisible = false;
      document.body.classList.remove('modal-open');

    },

    addUser() {
      let self = this;
      if (!self.newUser.username?.trim()) {
        return self.$awn.warning("Имя не может быть пустым.");
      }
      if (!self.newUser.phone?.trim()) {
        return self.$awn.warning("Телефон не может быть пустым.");
      }
      if (!/^\d+$/.test(self.newUser.phone)) {
        return self.$awn.warning("Номер телефона должен содержать только цифры.");
      }
      if (!self.newUser.city) {
        return self.$awn.warning("Выберите город");
      }

      axios.put('/api/workers/add/', self.newUser)
          .then(resp => {
            self.workers.push(resp.data);
            self.closeModal();
            console.log('Добавленный сотрудник:', resp.data);
            self.$awn.success('Сотрудник добавлен');
            this.newUser = {username: '', phone: '', city: null};
            self.init();
          })
          .catch(error => {
            self.closeModal()
            const message = error.response
                ? `Ошибка: ${JSON.stringify(error.response.data)}`
                : 'Ошибка сети';
            self.$awn.alert(message);
          });
    },

    deletePosition(p) {
      let self = this;
      const isConfirmed1 = confirm(`Вы собираетесь удалить должность "${p.name}". Это действие нельзя будет отменить.`);
      if (isConfirmed1) {
        const isConfirmed2 = confirm(`Вы уверены, что хотите удалить должность "${p.name}"?`);
        if (isConfirmed2) {
          axios.delete(`/api/position/${p.id}/`).then(function () {
            self.getPositions();
            self.$awn.success(`Должность "${p.name}" удалена`);
          }).catch(function (err) {
            console.log(err);
            self.$awn.alert(`Ошибка при удалении должности`);
          });
        }
      }
    },

    addPosition() {
      let self = this;
      const positionName = prompt("Введите название новой должности:");
      if (positionName) {
        self.newPosition.name = positionName;
        axios.put('/api/position/', self.newPosition)
            .then(function () {
              self.getPositions();
              self.newPosition = {name: null};
              self.$awn.success(`Должность ${positionName} успешно добавлена`);
            })
            .catch(function (err) {
              console.log(err);
              self.$awn.alert('Ошибка при создании должности');
            });
      }
    },

    savePosition(position) {
      if (!this.hasEntityChanged(position, this.originalPositions)) {
        this.$awn.info('Нет изменений для сохранения');
        return;
      }
      let self = this;
      axios.post(`/api/position/${position.id}/`, position)
          .then(() => {
            let index = self.originalPositions.findIndex(p => p.id === position.id);
            if (index !== -1) {
              self.originalPositions[index] = JSON.parse(JSON.stringify(position));
            }
            self.$awn.success(`Должность ${position.name} успешно сохранена`);
          })
          .catch((err) => {
            console.error(err);
            self.$awn.alert('Ошибка при сохранении должности');
          });
    },

    filteredShops() {
      return this.appShops.filter(shop => shop.is_capital === this.is_capital);
    },

    filteredShopsByCity(user) {
      if (!user || !user.city) return [];
      return this.appShops.filter(shop => shop.city_id === user.city);
    },

    checkShops(user, type) {
      if (type === -1) {
        this.$set(user, 'shops', []);
      } else {
        this.$set(user, 'shops', this.filteredShopsByCity(user).map(shop => shop.id));
      }
    },
  },
}
</script>

<style scoped>


#main_table thead th {
  position: sticky;
  top: 9px;
  background-color: white; /* Цвет фона, чтобы текст не просвечивал */
  z-index: 2;
}

table {
  min-width: 1000px; /* Минимальная ширина таблицы */
}

.tbl-scroll {
  width: 100%;
  overflow-x: auto; /* Восстанавливаем горизонтальную прокрутку */
  overflow-y: auto; /* Добавляем вертикальную прокрутку */
  max-height: 73vh; /* Ограничиваем высоту таблицы */
}


select, option {
  text-align: left;
}

.input-small {
  /*font-size: 0.8rem;*/
  line-height: 1.2rem;
  height: calc(1.5em + 0.15rem + 2px);
  padding: 0 0;

}

.input-wide {
  width: 24rem;
}

.input-phone {
  width: 9rem;
}

.table input, .table select {
  max-height: 22px;
  border-radius: 0;
  border: None;
  font-size: 0.8rem;
}

h4 {
  font-size: 1.5rem;
}

.list-group-item {
  border: 0;
  font-size: 0.4rem;
}

.nav-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.nav-tabs {
  margin: 0;
  padding: 0;
  list-style: none;
}

.header-title {
  margin: 0;
  text-align: right;
}

.badge {
  font-size: 90%;
  font-weight: 600;
}

.modal-content {
  width: 55%;
}

.error-cell {
  border: 2px solid #e73a3a;
}

.modal-backdrop {
  opacity: 0.5;
  background-color: #000;
}

#modal_shops {
  font-size: 12px;
}

i:hover {
  transform: scale(1.16);
}

.ml-2px {
  margin-left: 2px;
}

.form-check-input {
  width: 15px;
  height: 15px;

}
</style>

