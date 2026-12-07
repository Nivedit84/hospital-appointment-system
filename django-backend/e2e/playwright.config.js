const { defineConfig } = require('@playwright/test');

module.exports = defineConfig({
    testDir: './tests',

    forbidOnly: !!process.env.CI,
    retries: process.env.CI ? 1 : 0,
    workers: 1,

    use: {
        baseURL: process.env.BASE_URL || 'http://127.0.0.1:5500/',
        headless: !!process.env.CI,
        screenshot: 'only-on-failure',
        trace: 'on-first-retry',
    },

    reporter: [
        ['list'],
        ['html', { open: 'never' }]
    ],
});