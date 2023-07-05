<template>
  <div class="container">
    Stock
  </div>

</template>

<script>

// const products = JSON.parse(document.getElementById('AllProducts').innerText)
// const productX = {}
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
const moment = require('moment');
const cities = JSON.parse(document.getElementById('cities').innerText)

export default {
  name: 'WorkSchedule',
  data() {
    return {
      shop: {},
      items: [],
      message: null
    }
  },
  mounted() {
    this.getStock()

  },
  methods: {
    getStock() {
    },

    computed: {}

  }
}
</script>

<style scoped>

</style>
