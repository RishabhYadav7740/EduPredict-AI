import {defineConfig} from '@playwright/test'
export default defineConfig({
  testDir:'./e2e',
  workers:1,
  use:{baseURL:process.env.EDUPREDICT_E2E_URL || 'http://127.0.0.1:5173',
       channel:process.env.EDUPREDICT_BROWSER || 'msedge',
       viewport:{width:1440,height:1000},acceptDownloads:true},
})
