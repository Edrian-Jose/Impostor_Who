import 'vuetify/styles'
import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'

export default createVuetify({
  components,
  directives,
  theme: {
    defaultTheme: 'light',
    themes: {
      light: {
        colors: {
          primary: '#1976d2',
          secondary: '#424242',
          accent: '#82B1FF',
          error: '#e53935',
          success: '#43a047',
          warning: '#FB8C00',
          info: '#2196F3',
          impostor: '#e53935',
          player: '#43a047',
        },
      },
    },
  },
  defaults: {
    VBtn: {
      style: 'min-height: 44px; min-width: 44px;',
    },
    VCard: {
      rounded: 'lg',
    },
    VTextField: {
      variant: 'outlined',
      density: 'comfortable',
    },
  },
})
