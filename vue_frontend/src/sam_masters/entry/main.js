import Vue from "vue/dist/vue.js";

import { BootstrapVue } from 'bootstrap-vue';

const Workspace = () => import( /* webpackChunkName: "chunk-workspace" */ "../components/Workspace.vue");

// import './app.scss';

// import 'bootstrap/dist/css/bootstrap.css';
import 'bootstrap-vue/dist/bootstrap-vue.css';

Vue.config.productionTip = false;
Vue.config.devtool = true;

// Mount top level components
new Vue({
  el: "#app",
  components: {Workspace}
});
Vue.use(BootstrapVue);
