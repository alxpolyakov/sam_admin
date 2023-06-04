<template>

  <div class="text-center">
    <img class="logo" alt="Vue logo" src="../assets/logo.png">
    <span class="plus">+</span>




  </div>
</template>

<script>
  export default {
    name: 'Workspace',
    props: {
      msg: String
    },
    data () {
      return {
        staticRoot: ''
      }
    }
  }
</script>

<style scoped lang="scss">

</style>
