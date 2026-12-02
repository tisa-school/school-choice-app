import type {CapacitorConfig} from '@capacitor/cli';
const config:CapacitorConfig={
 appId:'org.unicornschool.tkzone',appName:'TK-ZONE',webDir:'mobile-shell',
 server:{url:'https://school-choice-app-hrvb.vercel.app',cleartext:false,errorPath:'offline.html'},
 ios:{contentInset:'automatic'},
 android:{allowMixedContent:false,webContentsDebuggingEnabled:false},
 plugins:{SplashScreen:{launchShowDuration:1200,launchAutoHide:true,backgroundColor:'#440CB0',showSpinner:false}},
};
export default config;
