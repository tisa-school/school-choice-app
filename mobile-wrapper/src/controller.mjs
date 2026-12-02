// No global listeners, classes or native plugin loading in a normal browser.
export async function startNativeBridge(runtime,loadPlugins,doc,win){
 if(!runtime.isNativePlatform())return {dispose:async()=>{},tapFeedback:async()=>{}};
 const plugins=await loadPlugins(),listeners=[];
 let disposed=false;
 doc.documentElement.classList.add('is-native');
 const safe=async work=>{try{return await work();}catch{return undefined;}};
 const tapFeedback=()=>disposed?Promise.resolve():safe(()=>plugins.haptics.impact({style:'LIGHT'}));
 if(runtime.getPlatform()==='android'){
  await safe(()=>plugins.status.setStyle({style:'DARK'}));
  await safe(()=>plugins.status.setBackgroundColor({color:'#F8F5FF'}));
  const listener=await plugins.app.addListener('backButton',({canGoBack})=>{if(disposed)return;if(canGoBack)win.history.back();else plugins.app.exitApp();});listeners.push(listener);
 }else await safe(()=>plugins.status.setStyle({style:'DARK'}));
 await safe(()=>plugins.splash.hide());
 const click=event=>{if(event.isTrusted===false)return;const target=event.target?.closest?.('[data-save-activity],[data-save-school],button.button');if(target&&!target.disabled&&(target.hasAttribute('data-save-activity')||target.hasAttribute('data-save-school')||target.type==='submit'))void tapFeedback();};
 doc.addEventListener('click',click,{capture:true});
 const dispose=async()=>{if(disposed)return;disposed=true;doc.removeEventListener('click',click,{capture:true});for(const listener of listeners)await safe(()=>listener.remove());};
 return {dispose,tapFeedback};
}
