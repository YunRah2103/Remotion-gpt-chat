import React,{useLayoutEffect} from 'react';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {AbsoluteFill,useCurrentFrame,useVideoConfig} from 'remotion';

type V=[number,number,number];
const clamp=(x:number)=>Math.max(0,Math.min(1,x));
const ease=(x:number)=>{x=clamp(x);return x*x*(3-2*x)};
const C:React.FC<{p:V;s:V;c:string;metal?:number;glow?:boolean}>=({p,s,c,metal=0,glow=false})=><mesh position={p} castShadow receiveShadow><boxGeometry args={s}/><meshStandardMaterial color={c} roughness={.62-metal*.3} metalness={metal} emissive={glow?c:'#000000'} emissiveIntensity={glow ? .7 : 0}/></mesh>;
const red='#b32e28',chrome='#c3c3b2',glass='#294958',rubber='#171a1d';
const Wheel:React.FC<{p:V;spin:number}>=({p,spin})=><group position={p} rotation={[0,0,spin]}><mesh rotation={[Math.PI/2,0,0]} castShadow><cylinderGeometry args={[.36,.36,.22,16]}/><meshStandardMaterial color={rubber} roughness={.95}/></mesh><mesh rotation={[Math.PI/2,0,0]}><cylinderGeometry args={[.23,.23,.24,12]}/><meshStandardMaterial color={chrome} metalness={.65} roughness={.4}/></mesh>{Array.from({length:5},(_,i)=><group key={i} rotation={[0,0,i*Math.PI*2/5]}><C p={[.13,0,.13]} s={[.17,.055,.02]} c="#32383a"/><C p={[.13,0,-.13]} s={[.17,.055,.02]} c="#32383a"/></group>)}</group>;
const Car:React.FC<{p?:V;spin?:number}>=({p=[0,0,0],spin=0})=><group position={p}>
<C p={[0,.46,0]} s={[3.64,.31,1.51]} c={red}/>
<C p={[0,.69,0]} s={[3.42,.25,1.48]} c={red}/>
<C p={[1.24,.87,0]} s={[1.08,.12,1.36]} c={red}/>
<C p={[1.65,.66,0]} s={[.29,.24,1.43]} c={red}/>
<C p={[-1.4,.88,0]} s={[.66,.16,1.38]} c={red}/>
<C p={[-.24,.98,0]} s={[1.72,.24,1.27]} c={red}/>
<C p={[-.24,1.17,0]} s={[1.4,.17,1.14]} c={glass}/>
<C p={[-.33,1.32,0]} s={[1.16,.13,1.07]} c={glass}/>
<C p={[-.41,1.43,0]} s={[.86,.13,1.03]} c={red}/>
<C p={[-.41,1.52,0]} s={[.66,.06,.93]} c={red}/>
{[-1,1].map(k=><group key={k}>
<C p={[.61,1.08,k*.57]} s={[.11,.24,.08]} c={red}/>
<C p={[-.42,1.2,k*.57]} s={[.08,.25,.08]} c={red}/>
<C p={[-.98,1.1,k*.55]} s={[.14,.2,.1]} c={red}/>
<C p={[1.32,.81,k*.64]} s={[.56,.25,.25]} c={red}/>
<C p={[-1.16,.81,k*.64]} s={[.63,.25,.25]} c={red}/>
<C p={[1.65,.83,k*.55]} s={[.12,.27,.29]} c="#fff2c8" glow/>
<C p={[-1.76,.72,k*.55]} s={[.07,.13,.29]} c="#ea4737" glow/>
<C p={[.25,.83,k*.754]} s={[.19,.04,.025]} c={chrome}/>
<C p={[.55,1.02,k*.77]} s={[.2,.11,.19]} c={red}/>
<Wheel p={[1.08,.36,k*.76]} spin={spin}/><Wheel p={[-1.14,.36,k*.76]} spin={spin}/>
</group>)}
<C p={[1.84,.47,0]} s={[.10,.12,1.46]} c={chrome} metal={.5}/>
<C p={[-1.84,.48,0]} s={[.10,.12,1.46]} c={chrome} metal={.5}/>
<C p={[-1.4,.99,0]} s={[.48,.025,.68]} c="#323333"/>
{Array.from({length:8},(_,i)=><C key={i} p={[-1.62+i*.058,1.01,0]} s={[.016,.025,.66]} c={chrome}/>)}
</group>;
const Person:React.FC<{p:V;coat:string;phase:number;gesture?:boolean}>=({p,coat,phase,gesture=false})=><group position={p}>
<C p={[0,.15,-.16]} s={[.25,.3,.23]} c="#252b31"/><C p={[0,.15,.16]} s={[.25,.3,.23]} c="#252b31"/>
<C p={[0,.57,0]} s={[.38,.55,.58]} c={coat}/>
<C p={[0,1.08,0]} s={[.38,.39,.4]} c="#dca978"/><C p={[-.025,1.29,0]} s={[.41,.11,.43]} c="#453126"/>
<C p={[.196,1.12,.11]} s={[.025,.055,.048]} c="#202427"/><C p={[.196,1.12,-.11]} s={[.025,.055,.048]} c="#202427"/>
{[-1,1].map(k=><group key={k} position={[0,.8,k*.37]} rotation={[0,0,gesture&&k===1?1.05+Math.sin(phase)*.15:Math.sin(phase+k)*.10]}><C p={[0,-.2,0]} s={[.19,.4,.18]} c={coat}/><C p={[0,-.43,0]} s={[.18,.13,.18]} c="#dca978"/></group>)}
</group>;
const starts=[0,105,240,375,510,660];
const titles=['IT WASN’T\nA 911.','THE 901','PEUGEOT\nOBJECTED.','ONE DIGIT\nCHANGED.','THE 911\nWAS BORN.'];
const captions=['The most famous Porsche almost had a different name.','In 1963, Porsche unveiled its new sports car as the 901.','Peugeot objected to the three-digit name with a zero in the middle.','In 1964, Porsche replaced the zero with a one.','And the Porsche 911 became an automotive icon.'];
const Set:React.FC<{stage:number;t:number}>=({stage,t})=>{
const road=stage===4;const desk=stage===2;
return <>
<color attach="background" args={[road?'#18313e':'#152027']}/><fog attach="fog" args={[road?'#18313e':'#152027',12,28]}/>
<ambientLight intensity={.75}/><hemisphereLight args={['#c4e4ff','#564337',1.2]}/>
<directionalLight position={[4,8,5]} intensity={3.0} color="#ffe0b4" castShadow shadow-mapSize-width={1024} shadow-mapSize-height={1024} shadow-camera-left={-7} shadow-camera-right={7} shadow-camera-top={7} shadow-camera-bottom={-7}/>
<directionalLight position={[-5,4,-4]} intensity={1.6} color="#86b7e8"/>
<C p={[0,-.23,0]} s={[12,.36,9]} c={road?'#343d43':'#58605d'}/>
{Array.from({length:12},(_,i)=><C key={i} p={[-5.5+i, -.039,0]} s={[.016,.013,9]} c="#353e40"/>)}
{Array.from({length:9},(_,i)=><C key={i} p={[0,-.036,-4+i]} s={[12,.012,.016]} c="#353e40"/>)}
{!road&&<><C p={[0,2.1,-3.5]} s={[12,4.2,.3]} c={desk?'#485456':'#35444a'}/>
{Array.from({length:7},(_,i)=><group key={i}><C p={[-5.4+i*1.8,1.9,-3.28]} s={[.12,3.9,.12]} c="#6d7470"/><C p={[-5.4+i*1.8,3.75,-3.1]} s={[.75,.12,.2]} c="#f9cf9a" glow/></group>)}
<C p={[0,.06,0]} s={[5.2,.16,2.8]} c="#242e30"/><C p={[0,.15,0]} s={[5.0,.025,2.65]} c="#a59b83"/>
</>}
{desk?<><C p={[0,.83,0]} s={[3.4,.16,1.9]} c="#8c664b"/>{[-1,1].map(k=><C key={k} p={[k*1.4,.38,0]} s={[.16,.8,1.3]} c="#523f31"/>)}<Person p={[-.8,0,-1.5]} coat="#384960" phase={t*7} gesture/><group position={[.35,.94,0]} rotation={[0,-.12,0]}><C p={[0,0,0]} s={[1.2,.035,.83]} c="#eee3ce"/>{Array.from({length:5},(_,i)=><C key={i} p={[0,.023,-.24+i*.115]} s={[.87,.009,.026]} c="#7b6a59"/>)}</group><C p={[1.1,.98,-.55]} s={[.48,.14,.37]} c="#242d33"/></>:<Car p={[road?-1.2+2.4*t:0,road?0:.17,0]} spin={road?-t*40:0}/>}
{stage===1&&<Person p={[-2.1,.0,1.2]} coat="#596c67" phase={t*7} gesture/>}
{stage===3&&<Person p={[-2.1,0,1.1]} coat="#536b75" phase={t*8} gesture/>}
{road&&<>{Array.from({length:11},(_,i)=><C key={i} p={[-5+i*1.2,-.02,1.5]} s={[.64,.025,.075]} c="#dfd3ad"/>)}{Array.from({length:8},(_,i)=><group key={i} position={[-6+i*1.8,0,-3.4]}><C p={[0,.52,0]} s={[.2,1.1,.2]} c="#66503e"/><C p={[0,1.25,0]} s={[.8,.75,.8]} c="#335649"/><C p={[0,1.8,0]} s={[.55,.45,.55]} c="#426957"/></group>)}</>}
</>};
const Camera:React.FC<{stage:number;t:number}>=({stage,t})=>{const {camera}=useThree();useLayoutEffect(()=>{const a=(stage===2?.55:stage===3?-.55:.78)-t*.27;const r=stage===2?7.0:stage===4?8.1:7.8-t*.55;camera.position.set(Math.cos(a)*r,3.3-t*.35,Math.sin(a)*r);camera.lookAt(stage===4?-.6+1.4*t:0,.72,0);camera.updateProjectionMatrix()},[camera,stage,t]);return null};
export const PorscheVoxel:React.FC=()=>{const f=useCurrentFrame();const {width,height}=useVideoConfig();const stage=Math.max(0,starts.slice(0,-1).reduce((a,v,i)=>f>=v?i:a,0));const t=(f-starts[stage])/(starts[stage+1]-starts[stage]);const enter=ease(t*8);
return <AbsoluteFill style={{background:'#101a21',fontFamily:'Arial, sans-serif',color:'#f4ede1'}}>
<ThreeCanvas width={width} height={height} shadows camera={{position:[6,3,5],fov:35,near:.1,far:50}} gl={{antialias:true,preserveDrawingBuffer:true}}><Camera stage={stage} t={t}/><Set stage={stage} t={t}/></ThreeCanvas>
<AbsoluteFill style={{background:'linear-gradient(180deg,#101a21 0%,#101a21dc 13%,transparent 38%,transparent 62%,#101a21ee 85%,#101a21 100%)',pointerEvents:'none'}}/>
<div style={{position:'absolute',top:100,left:76,right:76,display:'flex',justifyContent:'space-between',fontSize:27,letterSpacing:7,fontWeight:800}}><span>YUB / ARCHIVE</span><span style={{color:'#dba467'}}>0{stage+1}</span></div>
<div style={{position:'absolute',left:76,right:76,top:220,fontSize:100,fontWeight:900,letterSpacing:-4,lineHeight:.96,whiteSpace:'pre-line',opacity:enter,transform:'translateY('+((1-enter)*22)+'px)'}}>{titles[stage]}<div style={{width:100,height:7,background:'#df9e5f',marginTop:30}}/></div>
{stage===3&&<div style={{position:'absolute',top:1200,left:0,right:0,textAlign:'center',fontWeight:900,fontSize:110,letterSpacing:10,color:'#e8b47b'}}>{t<.48?'901':'911'}</div>}
<div style={{position:'absolute',left:76,right:100,bottom:245,fontSize:47,fontWeight:700,lineHeight:1.15,textShadow:'0 3px 12px #000'}}>{captions[stage]}</div>
<div style={{position:'absolute',left:76,right:76,bottom:164,height:4,background:'#ffffff38'}}><div style={{width:(f/659*100)+'%',height:4,background:'#dba467'}}/></div>
<div style={{position:'absolute',left:76,right:76,bottom:105,fontSize:23,letterSpacing:4,color:'#c6c8c1'}}>PORSCHE • 1963–1964</div>
</AbsoluteFill>};
