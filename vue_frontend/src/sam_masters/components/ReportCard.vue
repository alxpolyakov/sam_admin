<template>
  <div class="container">
    ReportCard
  </div>

</template>

<script>

// const products = JSON.parse(document.getElementById('AllProducts').innerText)
// const productX = {}
const axios = require('axios')
axios.defaults.xsrfHeaderName = "X-CSRFToken";
axios.defaults.xsrfCookieName = 'csrftoken';
// const currentShop = JSON.parse(document.getElementById('current-shop').innerText)
// const allShops = JSON.parse(document.getElementById('all-shops').innerText)


export default {
  name: 'ReportCard',
  data() {
    return {
      user: JSON.parse(document.getElementById('userData').innerText)
    }
  },
  components: {},
  mounted() {
    this.getStock()

  },
  methods: {
    save() {
    },
  },
  computed: {
  }
}
</script>

<style scoped>

</style>
