<template>
  <div class="container-fluid">
    <div class="row">
      <div class="col-12">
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
          <h3 class="header-title badge bg-warning">Мастера</h3>
        </div>
        <div class="tab-content mt-1">
          <div id="workers" role="tabpanel" class="tab-pane active">


            <ul class="list-group list-group-horizontal-sm">

              <li class="list-group-item p-1 ml-3">
                <button class="btn btn-info btn-z" @click="showAddWorkerModal">
                  +&nbsp;Добавить сотрудника
                </button>
              </li>

              <li class="list-group-item p-1 ml-3">
                <div class="btn-group btn-group-toggle" data-toggle="buttons">
                  <label class="btn btn-outline-info btn-z" @click="changeCities(1)" for="minskOrRegion1">
                    Минск
                    <input type="radio" v-model.lazy="minskOrRegion" :value="1"
                           :name="'minskOrRegion'" id="minskOrRegion1"
                           @input="changeCities(1)"></label>
                  <label class="btn btn-outline-info btn-z" @click="changeCities(-1)" for="minskOrRegion2">
                    <input type="radio" v-model.lazy="minskOrRegion" :value="0" id="minskOrRegion2"
                           :name="'minskOrRegion'"
                           @input="changeCities(-1)">
                    Регионы
                  </label>
                </div>
              </li>

              <li class="list-group-item p-1 ml-3">
                <select v-model.lazy="filterState" class="btn-info btn btn-z" style="height: 25px;"
                        @change="init()">
                  <option value="0">Активные и неактивные</option>
                  <option value="1">Активные</option>
                  <option value="2">Неактивные</option>
                </select>
              </li>

              <li class="list-group-item p-1 ml-3">
                <button class="btn btn-info btn-z" @click="saveWorker(workers)">
                  <i data-v-4d4f4093="" class="fa-solid fa-floppy-disk"></i>&nbsp;Сохранить все измения
                </button>
              </li>


              <!-- Модальное окно для добавления сотрудника -->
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
                        <label>ФИО</label>
                        <input type="text" class="form-control" v-model.lazy="newUser.username"
                               placeholder="Введите ФИО"/>
                      </div>
                      <div class="form-group">
                        <label>Телефон</label>
                        <input type="text" class="form-control" v-model.lazy="newUser.phone"
                               placeholder="Введите телефон"/>
                      </div>
                      <div class="form-group">
                        <label>Город</label>
                        <select class="form-control" v-model.lazy="newUser.city">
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

            </ul>

            <div class="row">
            </div>

            <table class="table table-responsive table-sm" id="main_table">
              <thead class="">
              <tr>
                <th>№</th>
                <th>Сотрудник</th>
                <th>Должность</th>
                <th>Город</th>
                <th>Телефон</th>
                <th>Доступные мастерские</th>
                <th>Активен</th>
                <th>Табель</th>
                <th></th>
              </tr>
              </thead>
              <tbody class="">
              <tr v-for="(u, idx) in workers" :key="u.id" :data-user-id="u.id">
                <td>{{ idx + 1 }}</td>
                <td style="width: 250px; min-width: 180px" data-field="username">
                  <input class="form-control input-small input-wide input-sm" v-model.lazy="u.username"
                         style="width: 100%">
                </td>
                <td class="form-group" style="width: 150px; min-width: 150px" data-field="position">
                  <select class="form-control input-small input-sm" v-model.lazy="u.position" style="width: 100%">
                    <option :value="null"></option>
                    <option v-for="p in positions" :key="p.id" :value="p.id" v-text="p.name"></option>
                  </select>
                </td>
                <td class="form-group" style="width: 140px; min-width: 140px" data-field="city">
                  <select class="form-control input-small input-sm" v-model.lazy.trim="u.city" style="width: 100%">
                    <option></option>
                    <option v-for="c in cities" :key="c.id" :value="c.id" v-text="c.name"></option>
                  </select>
                </td>

                <td class="form-group" style="min-width: 110px; width: 110px" data-field="phone">
                  <input class="form-control input-small input-phone input-sm" v-model.lazy="u.phone"
                         style="width: 100%">
                </td>
                <td style="min-width: 120px;">
                  <button class="btn btn-outline-secondary btn-sm text-left text-nowrap"
                          style="width: 100%; font-size: 0.8rem;"
                          data-toggle="modal" :data-target='"#modal-" + u.id'
                  >Мастерские ({{ u && u.shops && Array.isArray(u.shops) ? u.shops.length : 0 }})
                  </button>

                  <!--   модальное окно мастерских                 -->
                  <div class="modal fade" :id="'modal-' + u.id" tabindex="-1"
                       role="dialog" aria-labelledby="exampleModalLabel" aria-hidden="true">
                    <div class="modal-dialog modal-xl" role="document">
                      <div class="modal-content">
                        <div class="modal-header">
                          <h5 class="modal-title" id="exampleModalLabel">Мастерские для {{ u.username }}</h5>
                          <button type="button" class="close" data-dismiss="modal" aria-label="Закрыть">
                            <span aria-hidden="true">&times;</span>
                          </button>
                        </div>
                        <div class="modal-body">
                          <div class="row">
                            <div class="col-12">
                              <button class="btn btn-sm btn-outline-secondary" @click="checkShops(u, 0)">
                                Отметить все
                              </button>
                              &nbsp;
                              <button class="btn btn-sm btn-outline-secondary" @click="checkShops(u, 1)">
                                Отметить все в активных городах
                              </button>
                              &nbsp;
                              <button class="btn btn-sm btn-outline-secondary" @click="checkShops(u, -1)">
                                Снять отметку
                              </button> &nbsp;
                              <button class="btn btn-sm btn-primary" @click="saveWorker(u)" data-dismiss="modal">
                                Сохранить
                              </button>
                            </div>
                          </div>
                          <div class="row">
                            <div class="col-12">
                              <div class="form-check" v-for="s in filteredShops(u)" :key="s.id">
                                <input class="form-check-input" :value="s.id"
                                       type="checkbox" :id="`cb-${s.id}-${u.id}`" v-model.lazy="u.shops">
                                <label class="form-check-label" :for="`cb-${s.id}-${u.id}`"
                                       v-text="s.sort + '-' + s.name"></label>
                              </div>
                            </div>
                          </div>
                        </div>
                        <div class="modal-footer">
                          <button type="button" class="btn btn-secondary" data-dismiss="modal">Закрыть</button>
                        </div>
                      </div>
                    </div>
                  </div>


                </td>
                <td class="" data-field="is_active">
                  <div class="form-check">
                    <input class="form-check-input" v-model.lazy="u.is_active" type="checkbox">
                  </div>
                </td>
                <td class="" data-field="show_report">
                  <div class="form-check">
                    <input class="form-check-input" v-model.lazy="u.show_report" type="checkbox">
                  </div>
                </td>
                <td class="">
                  <div class="d-flex align-items-center">
                  <button class="btn btn-sm btn-primary" @click="saveWorker(u)" title="Сохранить">
                    <i class="fa-solid fa-floppy-disk"></i>
                  </button>
                  <button class="btn btn-sm btn-danger" @click="deleteWorker(u)" title="Удалить">
                    <i class="fa-solid fa-trash"></i>
                  </button>
                  </div>
                </td>

              </tr>
              </tbody>
            </table>
          </div>

          <div id="positions" role="tabpanel" class="tab-pane">
            <div class="row">


            </div>
            <div class="list-group list-group-horizontal-sm">
              <div class="list-group-item p-1 ml-3">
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
                      <input type="text" v-model.lazy="p.name" class="form-control input-small">
                    </td>
                    <td class="btn-group-xs nowrap">
                      <div class="d-flex align-items-center">

                      <button class="btn btn-sm btn-primary" @click="savePosition(p)">
                        <i class="fa-solid fa-floppy-disk"></i>
                      </button>
                      <button class="btn btn-sm btn-danger" @click="deletePosition(p)">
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
              <div class="list-group-item p-1 ml-3">
                <button data-toggle="modal" data-target="#add-city-modal" class="btn btn-info btn-z" @click="addCity">
                  +&nbsp;Добавить город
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
                    <th></th>
                  </tr>
                  </thead>
                  <tbody>
                  <tr v-for="(c, i) in cities" :key="c.id">
                    <td v-text="i+1"></td>
                    <td class="form-group">
                      <input type="text" v-model.lazy="c.name" class="form-control input-small">
                    </td>
                    <td class="form-group" style="width: 50px">
                      <input type="number" v-model.lazy="c.ordering" class="form-control input-small">
                    </td>
                    <td class="btn-group-xs nowrap">
                       <div class="d-flex align-items-center">
                      <button class="btn btn-sm btn-primary" @click="saveCity(c)">
                        <i class="fa-solid fa-floppy-disk"></i>
                      </button>
                      <button class="btn btn-sm btn-danger" @click="deleteCity(c)">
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
      is_capital: true,
      shopsX: shopsX,
      appShops: appShops,
      cities: cities,
      newUser: {
        username: '',
        phone: '',
        city: null,
      },
      filterState: 0,
      minskOrRegion: '1',
      positions: [],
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
    this.init()
  },

  methods: {

    async init() {
      if (isLoading) return; // Предотвращаем повторный вызов
      isLoading = true; // Устанавливаем флаг

      let self = this;
      NProgress.start(); // Запуск прогресс-бара

      try {
        let url = '/api/workers/?task=edit&is_capital=' + self.is_capital;
        let filter = parseInt(self.filterState);
        if (filter === 1) {
          url += '&state=1';
        } else if (filter === 2) {
          url += '&state=2';
        }

        const workersResponse = await axios.get(url);
        self.workers = workersResponse.data;

        await self.getPositions(); // Дожидаемся завершения загрузки должностей
      } catch (err) {
        console.log(err);
      } finally {
        NProgress.done(); // Завершение прогресс-бара после завершения всех запросов
        isLoading = false; // Сбрасываем флаг
      }
    },

    getCities() {
      let self = this
      axios.get('/api/city/').then(function (resp) {
        self.cities = resp.data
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
          break; // Выход из цикла, если значение прошло валидацию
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

    saveCity(c) {
      let self = this
      axios.post(`/api/city/${c.id}/`, c).then(function () {
        self.$awn.success(`Город ${c.name} успешно сохранен`);

      }).catch(function (err) {
        self.$awn.alert(`Город ${c.name} не удалось сохранить`);
        console.log(err);
      })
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
      } catch (err) {
        console.log(err);
      }
    },

    saveWorker(worker) {
    let self = this;

    const workersArray = Array.isArray(worker) ? worker : [worker];

    axios.post(`/api/workers/update/`, workersArray)
      .then(function (resp) {
        console.log(resp.data);
        if (resp.status >= 200 && resp.status < 300) {
          self.init();

          if (workersArray.length === 1) {
            self.$awn.success(`Мастер ${workersArray[0].username} сохранен`);
          } else {
            self.$awn.success(`Все мастера обновлены.`);
          }
        }
      })
      .catch(function (err) {
        console.log(err);
        if (err.response && err.response.data) {
          const errors = err.response.data;

          // Обработка ошибки валидации
          if (errors.error && errors.error.includes("Ошибка валидации данных пользователя")) {
            // Извлекаем ID пользователя и поле с ошибкой
            const errorMessage = errors.error;
            const userIdMatch = errorMessage.match(/пользователя (\d+):/);
            const fieldMatch = errorMessage.match(/'(\w+)':/);

            if (userIdMatch && fieldMatch) {
              const userId = parseInt(userIdMatch[1], 10);
              const field = fieldMatch[1];

              // Подсветка ячейки
              self.highlightErrorCell(userId, field);
            }
          }

          const errorMessages = Object.values(errors).flat().join(', ');
          self.$awn.alert(errorMessages);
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
            self.$awn.alert(`Ошибка при удалении мастера ${worker.username}`);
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
        cell.querySelector('input').placeholder = '8029xxxxxxx';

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
      // Ссылка на текущий компонент
      let self = this;
      // Валидация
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

    savePosition(p) {
      const self = this; // Сохраняем контекст
      axios.post(`/api/position/${p.id}/`, p)
          .then(() => {
            self.$awn.success(`Должность ${p.name} успешно сохранена`);
          })
          .catch((err) => {
            console.error(err);
            self.$awn.alert('Ошибка при сохранении должности');
          });
    },

    filteredShops() {
      if (this.is_capital === true) {

        return this.appShops.filter(shop => shop.is_capital === true);
      } else {
        return this.appShops.filter(shop => shop.is_capital === false);
      }
    },

    checkShops(user, type) {
      if (type === -1) {
        user.shops = [];
      } else if (type === 0) {
        user.shops = this.filteredShops(user).map(shop => shop.id);
      } else if (type === 1) {
        user.shops = this.filteredShops(user).map(shop => shop.id);
      }
    },

    changeCities(val) {
      let self = this;
      self.minskOrRegion = val;
      self.is_capital = true;
      self.is_capital = self.minskOrRegion > 0;
      self.init();
    },
  },
}
</script>

<style scoped>
.input-small {
  /*font-size: 0.8rem;*/
  line-height: 1.2rem;
  height: calc(1.5em + 0.15rem + 2px);
  padding: 0.175rem 0.75rem;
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

.form-check-input {
  margin-top: .2rem;
}

h4 {
  font-size: 1.5rem;
}

.list-group-item {
  border: 0;
  font-size: 0.4rem;
}

.nav-container {
  display: flex; /* Выравниваем элементы в ряд */
  justify-content: space-between; /* Размещаем элементы по бокам */
  align-items: center; /* Центрируем по вертикали */
}

.nav-tabs {
  margin: 0; /* Убираем отступы списка */
  padding: 0; /* Убираем внутренние отступы */
  list-style: none; /* Убираем маркеры списка */
}

.header-title {
  margin: 0; /* Убираем отступы у заголовка */
  text-align: right; /* Выравниваем текст по правому краю */
}

.badge {
  font-size: 90%;
  font-weight: 600;
}

.modal-content {
  width: 55%;
}
.error-cell {
  border: 3px solid #e73a3a;
  color: #e73a3a;
}
</style>
