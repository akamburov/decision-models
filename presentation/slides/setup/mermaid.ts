import { defineMermaidSetup } from '@slidev/types'

export default defineMermaidSetup(() => ({
  theme: 'base',
  themeVariables: {
    primaryColor: '#f0fdfa',
    primaryBorderColor: '#0d9488',
    primaryTextColor: '#111827',
    lineColor: '#6b7280',
    secondaryColor: '#fffbeb',
    tertiaryColor: '#f9fafb',
    fontFamily: 'Nunito Sans, system-ui, sans-serif',
    fontSize: '18px',
  },
}))
