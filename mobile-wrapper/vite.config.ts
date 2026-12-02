import {defineConfig} from 'vite';
export default defineConfig({build:{target:'es2020',outDir:'../static/community/native-wrapper',emptyOutDir:true,lib:{entry:'src/native-bridge.ts',name:'TKZoneNative',formats:['iife'],fileName:()=> 'bridge.js'}}});
