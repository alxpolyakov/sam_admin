import Vue from "vue/dist/vue.esm";
import VueAWN from "vue-awesome-notifications"
import {BootstrapVue} from 'bootstrap-vue';
import NProgress from 'nprogress';

const Workspace = () => import( /* webpackChunkName: "chunk-workspace" */ "../components/Workspace.vue");
const JobReport = () => import( /* webpackChunkName: "chunk-job-report" */ "../components/JobReport.vue");
const WorkSchedule = () => import(/* webpackChunkName: "chunk-work-schedule" */ '../components/WorkSchedule.vue');
const WorkScheduleMaster = () => import(/* webpackChunkName: "chunk-work-schedule-master" */ '../components/WorkScheduleMaster.vue');
const ShopStock = () => import(/* webpackChunkName: "chunk-shop-stock" */ '../components/ShopStock.vue');
const Products = () => import(/* webpackChunkName: "chunk-products" */ '../components/Products.vue');
const ProductsRequest = () => import(/* webpackChunkName: "chunk-products-request" */ '../components/ProductsRequest.vue');
const ProductsAccept = () => import(/* webpackChunkName: "chunk-products-accept" */ '../components/ProductsAccept.vue');
const ProductRequestAcceptList = () => import(/* webpackChunkName: "chunk-product-request-accept-list" */'../components/ProductRequestAcceptList');
const ProductRequestReport = () => import(/* webpackChunkName: "chunk-product-request-report" */ '../components/ProductRequestReport.vue');
const LoginControl = () => import(/* webpackChunkName: "chunk-login-control" */  '../components/LoginControl.vue');
const ReportCard = () => import(/* webpackChunkName: "chunk-report-card" */  '../components/ReportCard.vue');
const Workers = () => import(/* webpackChunkName: "chunk-workers" */  '../components/Workers.vue');
const Shops = () => import(/* webpackChunkName: "chunk-shops" */  '../components/Shops.vue');
const ScheduleConfig = () => import(/* webpackChunkName: "chunk-schedule-config" */  '../components/ScheduleConfig.vue');
const ReportWorkers = () => import(/* webpackChunkName: "chunk-report-workers" */  '../components/ReportWorkers.vue');
const ReportShops = () => import(/* webpackChunkName: "chunk-report-shops" */  '../components/ReportShops.vue');
const ReportProductsBalance = () => import(/* webpackChunkName: "chunk-report-balance" */  '../components/ReportProductsBalance.vue');
const StorageAdmin = () => import(/* webpackChunkName: "chunk-storage-admin" */  '../components/StorageAdmin.vue');
const ProductRequestsEquip = () => import(/* webpackChunkName: "chunk-requests-equip" */'../components/ProductRequestsEquip.vue');
const StorageRefillReport = () => import(/*  webpackChunkName: "chunk-storage-refill-report" */'../components/StorageRefillReport.vue');
const TruncatedText = () => import('../components/snippets/TruncaterdText.vue')
// import './app.scss';

// import 'bootstrap/dist/css/bootstrap.css';
import 'bootstrap-vue/dist/bootstrap-vue.css';
import './all.css';
import 'vue-awesome-notifications/dist/styles/style.css';

Vue.config.productionTip = false;
Vue.config.devtool = true;

// Mount top level components
new Vue({
    el: "#app",
    components: {
        Workspace, WorkSchedule, WorkScheduleMaster, ShopStock, Products,
        ProductsRequest, ProductsAccept, JobReport,
        ProductRequestAcceptList, ProductRequestReport,
        LoginControl, ReportCard, Workers, Shops, ScheduleConfig,
        ReportWorkers, ReportShops, ReportProductsBalance, StorageAdmin, ProductRequestsEquip,
        StorageRefillReport, TruncatedText,
    }
});
Vue.use(BootstrapVue);

const awn_options = {
    position: 'top-right',
    animationDuration: 50,
    durations: {
        global: 3000,
    },
    maxNotifications: 2,
    icons: {
        enabled: false,
    },

    labels: {
        success: '',
        info: '',
        warning: '',
        error: '',
        confirm: '',
        confirmOk: 'Да',
        confirmCancel: 'Отмена',
    },
};
Vue.use(VueAWN, awn_options)

NProgress.configure({
    showSpinner: false, // Включаем вращающийся кружок
    minimum: 0.5,      // Минимальный прогресс
    easing: 'ease',    // Анимация
    speed: 1000,        // Скорость анимации
    trickle: true,     // Постепенное увеличение прогресса
    trickleSpeed: 900, // Скорость увеличения прогресса
});

