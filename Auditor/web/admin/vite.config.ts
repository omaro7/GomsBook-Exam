import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
export default defineConfig({base:'/auditor/admin/',plugins:[react()],server:{proxy:{'/auditor/api':{target:'http://localhost:18080',changeOrigin:true}}}});
