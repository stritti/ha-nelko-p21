import { defineConfig, type DefaultTheme } from 'vitepress'

const repository = 'https://github.com/stritti/ha-nelko-p21'
const upstream = 'https://github.com/merlinschumacher/nelko-p21-print'

interface Texts {
  guide: string
  changes: string
  start: string
  requirements: string
  hardware: string
  installation: string
  use: string
  printing: string
  examples: string
  entities: string
  troubleshooting: string
  project: string
  development: string
  edit: string
  footer: string
}

// Both languages have the same pages, so the language menu keeps the current page.
function pages(prefix: string, t: Texts): DefaultTheme.Config {
  return {
    nav: [
      { text: t.guide, link: `${prefix}/installation` },
      { text: t.changes, link: `${repository}/releases` },
    ],
    sidebar: [
      {
        text: t.start,
        items: [
          { text: t.requirements, link: `${prefix}/requirements` },
          { text: t.hardware, link: `${prefix}/hardware` },
          { text: t.installation, link: `${prefix}/installation` },
        ],
      },
      {
        text: t.use,
        items: [
          { text: t.printing, link: `${prefix}/printing` },
          { text: t.examples, link: `${prefix}/examples` },
          { text: t.entities, link: `${prefix}/entities` },
          { text: t.troubleshooting, link: `${prefix}/troubleshooting` },
        ],
      },
      { text: t.project, items: [{ text: t.development, link: `${prefix}/development` }] },
    ],
    editLink: { pattern: `${repository}/edit/main/docs/:path`, text: t.edit },
    footer: { message: t.footer },
  }
}

export default defineConfig({
  base: '/ha-nelko-p21/',
  head: [['link', { rel: 'icon', href: '/ha-nelko-p21/logo.png' }]],
  locales: {
    root: {
      label: 'English',
      lang: 'en',
      title: 'Nelko P21 for Home Assistant',
      description: 'Print labels on the Nelko P21 locally from Home Assistant',
      themeConfig: pages('', {
        guide: 'Guide',
        changes: 'Changelog',
        start: 'Getting started',
        requirements: 'Requirements',
        hardware: 'Recommended hardware',
        installation: 'Installation',
        use: 'Usage',
        printing: 'Printing',
        examples: 'Examples',
        entities: 'Entities and options',
        troubleshooting: 'Troubleshooting',
        project: 'Project',
        development: 'Development',
        edit: 'Edit this page',
        footer: `AGPL-3.0. Based on <a href="${upstream}">nelko-p21-print</a>. Not an official Nelko product.`,
      }),
    },
    de: {
      label: 'Deutsch',
      lang: 'de',
      title: 'Nelko P21 für Home Assistant',
      description: 'Etiketten mit dem Nelko P21 lokal aus Home Assistant drucken',
      themeConfig: {
        ...pages('/de', {
          guide: 'Anleitung',
          changes: 'Änderungen',
          start: 'Einstieg',
          requirements: 'Voraussetzungen',
          hardware: 'Hardware-Empfehlung',
          installation: 'Installation',
          use: 'Verwenden',
          printing: 'Drucken',
          examples: 'Beispiele',
          entities: 'Entitäten und Optionen',
          troubleshooting: 'Fehlerbehebung',
          project: 'Projekt',
          development: 'Entwicklung',
          edit: 'Seite bearbeiten',
          footer: `AGPL-3.0. Basiert auf <a href="${upstream}">nelko-p21-print</a>. Kein offizielles Produkt von Nelko.`,
        }),
        outline: { label: 'Auf dieser Seite' },
        docFooter: { prev: 'Zurück', next: 'Weiter' },
        langMenuLabel: 'Sprache wechseln',
        darkModeSwitchLabel: 'Darstellung',
        sidebarMenuLabel: 'Menü',
        returnToTopLabel: 'Nach oben',
      },
    },
  },
  themeConfig: {
    logo: '/logo.png',
    siteTitle: 'Nelko P21',
    socialLinks: [{ icon: 'github', link: repository }],
    search: {
      provider: 'local',
      options: {
        locales: {
          de: {
            translations: {
              button: { buttonText: 'Suchen', buttonAriaLabel: 'Suchen' },
              modal: {
                noResultsText: 'Keine Treffer für',
                resetButtonTitle: 'Zurücksetzen',
                footer: { selectText: 'auswählen', navigateText: 'wechseln', closeText: 'schließen' },
              },
            },
          },
        },
      },
    },
  },
})
