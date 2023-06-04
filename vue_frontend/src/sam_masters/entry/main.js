import Vue from "vue/dist/vue.js";
const Workspace = () => import( /* webpackChunkName: "chunk-workspace" */ "../components/Workspace.vue");

Vue.config.productionTip = false;

// Mount top level components
new Vue({
  el: "#app",
  components: {Workspace}
});
