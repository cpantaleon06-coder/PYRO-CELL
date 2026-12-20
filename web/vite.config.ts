import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// three.js se reparte en trozos que el navegador baja en paralelo y guarda en caché por separado
// (cambiar el visor no invalida three). Solo se piden cuando el visor 3D entra en pantalla.
const nm = (p: string) => new RegExp(`[\\\\/]node_modules[\\\\/]${p}`)

export default defineConfig({
  plugins: [react(), tailwindcss()],
  build: {
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups: [
            { name: 'three-core', test: nm('three[\\\\/]build[\\\\/]three\\.core'), priority: 30 },
            { name: 'three-webgl', test: nm('three[\\\\/]build'), priority: 20 },
            { name: 'three-addons', test: nm('three[\\\\/]examples'), priority: 10 },
            { name: 'react', test: nm('(react|react-dom|scheduler)[\\\\/]'), priority: 5 },
          ],
        },
      },
    },
  },
})
