import {Capacitor} from '@capacitor/core';
import {startNativeBridge} from './controller.mjs';
// Django serves this IIFE; its Python server never imports native plugins.
let active:{dispose:()=>Promise<void>;tapFeedback:()=>Promise<unknown>}|undefined;
export function tapFeedback(){if(!Capacitor.isNativePlatform())return Promise.resolve();return active?.tapFeedback()||Promise.resolve();}
if(Capacitor.isNativePlatform()){
 let generation=0;
 async function initialise(){
  const current=++generation;
  const bridge=await startNativeBridge(Capacitor,async()=>{
   const [{App},{StatusBar},{SplashScreen},{Haptics}]=await Promise.all([
    import('@capacitor/app'),import('@capacitor/status-bar'),import('@capacitor/splash-screen'),import('@capacitor/haptics')]);
   return {app:App,status:StatusBar,splash:SplashScreen,haptics:Haptics};
  },document,window);
  if(current!==generation)await bridge.dispose();else active=bridge;
 }
 window.addEventListener('pagehide',()=>{generation++;void active?.dispose();active=undefined;});
 window.addEventListener('pageshow',event=>{if(event.persisted)void initialise().catch(()=>{});});
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',()=>{void initialise().catch(()=>{});},{once:true});
 else void initialise().catch(()=>{});
}
