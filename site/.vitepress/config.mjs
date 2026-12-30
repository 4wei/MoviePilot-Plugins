import { defineConfig } from 'vitepress'

export default defineConfig({
  base: '/MoviePilot-Plugins/',
  title: 'DirectResourceSearch',
  description: 'MoviePilot V3 通用资源直搜插件文档',
  cleanUrls: true,
  head: [
    ['link', { rel: 'icon', href: '/MoviePilot-Plugins/logo.png' }],
  ],
  themeConfig: {
    logo: '/logo.png',
    socialLinks: [
      { icon: 'github', link: 'https://github.com/4wei/MoviePilot-Plugins' },
    ],
  },
  locales: {
    root: {
      label: '中文',
      lang: 'zh-CN',
      themeConfig: {
        nav: [
          { text: '首页', link: '/' },
          { text: '设计初衷', link: '/why' },
          { text: '安装', link: '/install' },
          { text: '配置', link: '/config' },
          { text: '安全说明', link: '/security' },
          { text: 'FAQ', link: '/faq' },
        ],
        sidebar: [
          {
            text: '使用指南',
            items: [
              { text: '概览', link: '/' },
              { text: '设计初衷与对比', link: '/why' },
              { text: '安装与更新', link: '/install' },
              { text: '配置说明', link: '/config' },
              { text: '安全与隐私', link: '/security' },
              { text: '常见问题', link: '/faq' },
            ],
          },
        ],
      },
    },
    en: {
      label: 'English',
      lang: 'en-US',
      link: '/en/',
      themeConfig: {
        nav: [
          { text: 'Home', link: '/en/' },
          { text: 'Why', link: '/en/why' },
          { text: 'Install', link: '/en/install' },
          { text: 'Config', link: '/en/config' },
          { text: 'Security', link: '/en/security' },
          { text: 'FAQ', link: '/en/faq' },
        ],
        sidebar: [
          {
            text: 'Guide',
            items: [
              { text: 'Overview', link: '/en/' },
              { text: 'Why & Comparison', link: '/en/why' },
              { text: 'Installation', link: '/en/install' },
              { text: 'Configuration', link: '/en/config' },
              { text: 'Security & Privacy', link: '/en/security' },
              { text: 'FAQ', link: '/en/faq' },
            ],
          },
        ],
      },
    },
  },
})
