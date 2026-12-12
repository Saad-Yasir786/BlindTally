import { createApp } from 'vue'
import '@fontsource-variable/archivo/standard.css'
import '@fontsource/jetbrains-mono/400.css'
import './styles.css'
import App from './App.vue'
import router from './router'
import { wire } from './fx'

wire()
createApp(App).use(router).mount('#app')
