import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { federation } from '@module-federation/vite'

export default defineConfig({
  plugins: [
    vue(),
    federation({
      name: 'DirectResourceSearch',
      filename: 'assets/remoteEntry.js',
      exposes: {
        './AppPage': './src/components/AppPage.vue',
        './Page': './src/components/Page.vue',
        './Config': './src/components/Config.vue',
        './Dashboard': './src/components/Dashboard.vue',
      },
      dts: false,
      shared: {
        vue: {
          requiredVersion: false,
          import: false,
        },
        vuetify: {
          requiredVersion: false,
          import: false,
          singleton: true,
        },
      },
    }),
  ],
  build: {
    target: 'esnext',
    outDir: '../dist',
    cssCodeSplit: true,
    assetsDir: 'assets',
    emptyOutDir: true,
  },
})
