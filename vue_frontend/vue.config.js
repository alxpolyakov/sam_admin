const BundleTracker = require("webpack-bundle-tracker");
const BundleAnalyzerPlugin = require("webpack-bundle-analyzer").BundleAnalyzerPlugin;


const pages = {
    'main': {
        entry: './src/sam_masters/entry/main.js',
        chunks: ['chunk-vendors', 'chunk-common', 'chunk-state', 'chunk-workspace',
            'chunk-shop-stock', 'chunk-products', 'chunk-products-request',
            'chunk-products-accept', 'chunk-job-report',
            'chunk-product-request-accept-list', 'chunk-product-request-report',
            'chunk-login-control', 'chunk-workers', 'chunk-shops', 'chunk-report-card',
            'chunk-schedule-config', 'chunk-report-workers', 'chunk-report-shops',
            'chunk-report-balance', 'chunk-storage-admin', 'chunk-requests-equip',
            'chunk-storage-refill-report', 'chunk-work-schedule-master', 'chunk-work-schedule'

        ]
    },
};

module.exports = {
    pages: pages,
    filenameHashing: true,
    productionSourceMap: false,
    publicPath: process.env.NODE_ENV === 'production' ? '/static/vue'
        : 'http://localhost:8080/',
    outputDir: '../static/vue/',
    configureWebpack: {
        output: {
            hashFunction: 'sha256',
            hashDigestLength: 8,
        }
    },

    chainWebpack: config => {

        config.optimization
            .splitChunks({
                cacheGroups: {
                    state: {
                        /* As vuex state is not needed in all our entry points, we isolate it
                         * in a separate chunk to be loaded only where needed.
                         */
                        test: /[\\/]node_modules[\\/](vuex|vuex-persisted-state)/,
                        name: "chunk-state",
                        chunks: "all",
                        priority: 5
                    },
                    vendor: {
                        /* This chunk contains modules that may be used in all entry points,
                         * including Vue itself
                         */
                        test: /[\\/]node_modules[\\/]/,
                        name: "chunk-common",
                        chunks: "all",
                        priority: 1
                    },
                },
            });

        Object.keys(pages).forEach(page => {
            config.plugins.delete(`html-${page}`);
            config.plugins.delete(`preload-${page}`);
            config.plugins.delete(`prefetch-${page}`);
        });


        config
            .plugin('BundleTracker')
            .use(BundleTracker, [{
                path: '../vue_frontend/',
                filename: 'webpack-stats.json'
            }]);

        // Uncomment below to analyze bundle sizes
        // config.plugin("BundleAnalyzerPlugin").use(BundleAnalyzerPlugin);

        // config.resolve.alias
        // .set('__STATIC__', 'static')

        config.devServer
            .public('http://localhost:8080')
            .host('localhost')
            .port(8080)
            .hotOnly(true)
            .watchOptions({poll: 1000})
            .https(false)
            .headers({"Access-Control-Allow-Origin": ["*"]})

    }
};

