<template>
  <div class="container-fluid">
    <div class="row">
      <div class="col-4">
        <h5>Участвуют в расписании</h5>
      </div>
      <div class="col-8 text-right">
          <button  class=" btn btn-primary" @click="save()"><i class="fa-solid fa-floppy-disk"></i>&nbsp;Сохранить</button>

      </div>
    </div>
    <div class="row">
      <div class="col-4 px-3" >
        <draggable v-model="active" group="people" @start="drag=true" @end="drag=false"
                   @change="logActive"

        >
          <button class="btn btn-outline-secondary btn-sm btn-block text-left"
                v-for="(u, idx) in active" :key="idx"
                v-text="`${u.sort_schedule}. ${u.username}`"

          ></button>
        </draggable>

      </div>
      <div class="col-4 px-3" >
        <draggable v-model="inactive" group="people" @start="drag=true"
                   @end="drag=false" @change="logInactive"
        >
          <button class="btn btn-outline-secondary btn-sm btn-block  text-left"
                v-for="(u, idx) in inactive" :key="idx"
                v-text="`${u.username}`"

        ></button>
        </draggable>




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
import draggable from 'vuedraggable'


export default {
  name: 'ScheduleConfig',
  components: {draggable},
  data() {
    return {
      users: [],
      drag: false,
      active: [],
      inactive: []
    }
  },
  mounted() {
    this.init()
  },
  methods: {
    init() {
      let self = this
      axios.get('/api/workers/?task=schedule-config').then(function (resp) {
        self.users = resp.data
        self.users.forEach(function (u) {
          if(u.sort_schedule === null){
            self.inactive.push(u)
          } else {
            self.active.push(u)
          }
        })
      }).catch(function (err) {
        console.log(err)
      })
    },
    save(){
      let self =this
      let data = [...self.active, ...self.inactive]
      axios.post('/api/workers/sort/', data).then(function (resp) {
        console.log(resp.data)
        self.init()
        alert('Данные сохранены')
      }).catch(function (err) {
        console.log(err)
      })
    },
    logActive(el){
      console.log('logActive', el)
      if(el.moved !== undefined) {
        let c = 1
        this.active.forEach(function (u) {
          u.sort_schedule = c
          c++
        })
      }
      if(el.added !== undefined) {
        let c = 1
        this.active.forEach(function (u) {
          u.sort_schedule = c
          c++
        })
      }
      if(el.removed !== undefined) {
        this.active.splice(el.removed.oldIndex, 0)
      }
      this.active.sort(function(a, b){
        let x = a.username.toLowerCase();
        let y = b.username.toLowerCase();
        if (x < y) {return -1;}
        if (x > y) {return 1;}
        return 0;})
    },
    logInactive(el){
      console.log('logInactive', el)
      if(el.removed !== undefined) {
        this.inactive.splice(el.removed.oldIndex, 0)
      }
      if(el.added !== undefined) {
        this.inactive.forEach(function (u) {
          u.sort_schedule = null
        })
      }
      this.inactiveinactive.sort(function(a, b){
        let x = a.username.toLowerCase();
        let y = b.username.toLowerCase();
        if (x < y) {return -1;}
        if (x > y) {return 1;}
        return 0;})
    },




    //   const itemID = evt.dataTransfer.getData('itemID')
    //   const item = this.items.find((item) => item.id == itemID)
    //   console.log(itemID, item)
    //
    //   if (col == null) {
    //     item.sort_schedule = null
    //   } else {
    //     console.log(evt)
    //     item.sort_schedule = 1
    //   }
    // }
  },

  computed: {
    // activeUsers(){
    //   let res = []
    //   this.users.forEach(function (u) {
    //     if(u.sort_schedule!==null){
    //       res.push(u)
    //     }
    //   })
    //   function cmp(a, b){
    //     return a.sort_schedule - b.sort_schedule
    //   }
    //   res.sort(cmp)
    //   return res
    // },
    // inactiveUsers(){
    //   let res = []
    //   this.users.forEach(function (u) {
    //     if(u.sort_schedule===null){
    //       res.push(u)
    //     }
    //   })
    //   function cmp(a, b){
    //     return a.username.localeCompare(b.username)
    //   }
    //   res.sort(cmp)
    //   return res
    //
    //
    // }

  }

}
</script>

<style scoped>
.tbl-scroll {
  max-width: 100%;
  overflow-x: scroll;
}
.rest {
  color: #721c24;
}
.currentUser {
  background-color: yellow;
}
.table-sm th, .table-sm td {
   padding: 0.15rem;
  font-size: 1rem;
}
option.busy {
  background-color: #721c24;
}
.btn-outline-secondary {
  color: #212529;
}
</style>
