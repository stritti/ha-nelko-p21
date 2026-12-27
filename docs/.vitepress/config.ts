import { defineConfig } from 'vitepress'

const repository = 'https://github.com/stritti/ha-nelko-p21'

export default defineConfig({
  lang: 'de-DE',
  title: 'Nelko P21 für Home Assistant',
  description: 'Etiketten mit dem Nelko P21 lokal aus Home Assistant drucken',
  base: '/ha-nelko-p21/',
  head: [['link', { rel: 'icon', href: '/ha-nelko-p21/logo.png' }]],
  themeConfig: {
    logo: '/logo.png',
    siteTitle: 'Nelko P21',
    nav: [
      { text: 'Anleitung', link: '/installation' },
      { text: 'Änderungen', link: `${repository}/releases` },
    ],
    sidebar: [
      {
        text: 'Einstieg',
        items: [
          { text: 'Voraussetzungen', link: '/voraussetzungen' },
          { text: 'Hardware-Empfehlung', link: '/hardware' },
          { text: 'Installation', link: '/installation' },
        ],
      },
      {
        text: 'Verwenden',
        items: [
          { text: 'Drucken', link: '/drucken' },
          { text: 'Beispiele', link: '/beispiele' },
          { text: 'Entitäten und Optionen', link: '/entitaeten' },
          { text: 'Fehlerbehebung', link: '/fehlerbehebung' },
        ],
      },
      { text: 'Projekt', items: [{ text: 'Entwicklung', link: '/entwicklung' }] },
    ],
    socialLinks: [{ icon: 'github', link: repository }],
    editLink: { pattern: `${repository}/edit/main/docs/:path`, text: 'Seite bearbeiten' },
    search: {
      provider: 'local',
      options: {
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
    outline: { label: 'Auf dieser Seite' },
    docFooter: { prev: 'Zurück', next: 'Weiter' },
    darkModeSwitchLabel: 'Darstellung',
    sidebarMenuLabel: 'Menü',
    returnToTopLabel: 'Nach oben',
    footer: {
      message:
        'AGPL-3.0. Basiert auf <a href="https://github.com/merlinschumacher/nelko-p21-print">nelko-p21-print</a>. Kein offizielles Produkt von Nelko.',
    },
  },
})
