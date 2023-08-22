import Vue from "vue/dist/vue.js";

import { BootstrapVue } from 'bootstrap-vue';

const Workspace = () => import( /* webpackChunkName: "chunk-workspace" */ "../components/Workspace.vue");
const JobReport = () => import( /* webpackChunkName: "chunk-job-report" */ "../components/JobReport.vue");
const WorkSchedule = () => import(/* webpackChunkName: "chunk-work-schedule" */ '../components/WorkSchedule.vue');
const ShopStock = () => import(/* webpackChunkName: "chunk-shop-stock" */ '../components/ShopStock.vue');
const Products = () => import(/* webpackChunkName: "chunk-products" */ '../components/Products.vue');
const ProductsRequest = () => import(/* webpackChunkName: "chunk-products-request" */ '../components/ProductsRequest.vue');
const ProductsRequestList = () => import(/* webpackChunkName: "chunk-product-requests-list" */ '../components/ProductsRequestList.vue');
const ProductRequestAcceptList = () => import(/* webpackChunkName: "chunk-product-request-accept-list" */'../components/ProductRequestAcceptList');
const ProductRequestReport = () => import(/* webpackChunkName: "chunk-product-request-report" */ '../components/ProductRequestReport.vue');
const LoginControl = () => import(/* webpackChunkName: "chunk-login-control" */  '../components/LoginControl.vue');
// import './app.scss';

// import 'bootstrap/dist/css/bootstrap.css';
import 'bootstrap-vue/dist/bootstrap-vue.css';

Vue.config.productionTip = false;
Vue.config.devtool = true;

// Mount top level components
new Vue({
  el: "#app",
  components: {Workspace, WorkSchedule, ShopStock, Products,
    ProductsRequest, ProductsRequestList, JobReport,
  ProductRequestAcceptList, ProductRequestReport,
  LoginControl}
});
Vue.use(BootstrapVue);
