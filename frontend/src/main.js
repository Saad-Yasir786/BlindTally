import { createApp } from 'vue'
import '@fontsource-variable/bricolage-grotesque'
import '@fontsource/instrument-sans/400.css'
import '@fontsource/instrument-sans/600.css'
import '@fontsource/jetbrains-mono/400.css'
import './styles.css'
import App from './App.vue'
import router from './router'

createApp(App).use(router).mount('#app')
