import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {startNativeBridge} from '../src/controller.mjs';
function fixture(platform='android'){
 const calls=[],events={};let back;
 const doc={documentElement:{classList:{add:v=>calls.push(v)}},addEventListener:(name,fn)=>events[name]=fn,removeEventListener:(name,fn)=>{if(events[name]===fn)delete events[name];}};
 const plugins={app:{addListener:async(name,fn)=>{back=fn;return{remove:async()=>calls.push('remove')};},exitApp:()=>calls.push('exit')},status:{setStyle:async value=>calls.push(value.style),setBackgroundColor:async value=>calls.push(value.color)},splash:{hide:async()=>calls.push('splash')},haptics:{impact:async value=>calls.push(value.style+' haptic')}};
 return {calls,events,doc,plugins,back:value=>back(value),runtime:{isNativePlatform:()=>true,getPlatform:()=>platform},win:{history:{back:()=>calls.push('back')}}};
}
test('web never loads plugins, touches DOM, or attaches native listeners',async()=>{
 const bridge=await startNativeBridge({isNativePlatform:()=>false},()=>{throw Error('Plugin loaded on web');},null,null);
 await bridge.tapFeedback();await bridge.dispose();
});
test('Android config, back/root handling, trusted haptics, and idempotent cleanup',async()=>{
 const f=fixture();const bridge=await startNativeBridge(f.runtime,async()=>f.plugins,f.doc,f.win);
 assert.deepEqual(f.calls,['is-native','DARK','#F8F5FF','splash']);
 f.back({canGoBack:true});f.back({canGoBack:false});assert.deepEqual(f.calls.slice(-2),['back','exit']);
 f.events.click({isTrusted:true,target:{closest:()=>({disabled:false,type:'submit',hasAttribute:()=>false})}});
 await Promise.resolve();assert.ok(f.calls.includes('LIGHT haptic'));
 await bridge.dispose();await bridge.dispose();assert.equal(f.calls.filter(v=>v==='remove').length,1);assert.equal(f.events.click,undefined);
 const count=f.calls.length;f.back({canGoBack:true});await bridge.tapFeedback();assert.equal(f.calls.length,count);
});
test('iOS uses dark text for the white website header and no Android back listener',async()=>{
 const f=fixture('ios');const bridge=await startNativeBridge(f.runtime,async()=>f.plugins,f.doc,f.win);
 assert.deepEqual(f.calls,['is-native','DARK','splash']);await bridge.dispose();
});
test('unsupported status-bar/haptics operations do not break navigation',async()=>{
 const f=fixture();f.plugins.status.setBackgroundColor=async()=>{throw Error('Unsupported');};f.plugins.haptics.impact=async()=>{throw Error('Unsupported');};
 const bridge=await startNativeBridge(f.runtime,async()=>f.plugins,f.doc,f.win);await bridge.tapFeedback();f.back({canGoBack:true});assert.ok(f.calls.includes('back'));await bridge.dispose();
});
test('only the production HTTPS site is configured; offline shell and bridge are present',()=>{
 const config=fs.readFileSync('capacitor.config.ts','utf8');assert.match(config,/url:'https:\/\/school-choice-app-hrvb\.vercel\.app'/);assert.match(config,/cleartext:false/);assert.doesNotMatch(config,/allowNavigation|\*/);
 assert.ok(fs.existsSync('mobile-shell/offline.html'));const html=fs.readFileSync('mobile-shell/offline.html','utf8');assert.match(html,/No internet connection/);assert.match(html,/viewport-fit=cover/);
 const js=fs.readFileSync('mobile-shell/offline.js','utf8');assert.match(js,/location.replace\(target\)/);assert.doesNotMatch(js,/token|password|localStorage|fetch\(/);
 assert.ok(fs.existsSync('../static/community/native-wrapper/bridge.js'));
});
