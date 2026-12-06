import {chromium} from 'playwright';
import {createServer} from 'node:http';
import {readFile,mkdir,mkdtemp,rm} from 'node:fs/promises';
import {resolve,dirname,extname,join,relative,isAbsolute} from 'node:path';
import {fileURLToPath} from 'node:url';
import {tmpdir} from 'node:os';
import {spawnSync} from 'node:child_process';
const root=dirname(fileURLToPath(import.meta.url)),args=process.argv.slice(2);
function arg(k,d){const i=args.indexOf('--'+k);return i<0?d:args[i+1]}
const width=Number(arg('width',1080)),height=Number(arg('height',1920)),fps=Number(arg('fps',60)),seconds=Number(arg('seconds',3)),out=resolve(arg('out','out/master.mp4')),frames=Math.round(fps*seconds);
if(![width,height,fps,frames].every(Number.isSafeInteger)||width<2||height<2||width%2||height%2||fps<1||fps>120||frames<1||frames>7200||width*height>8294400)throw Error('invalid dimensions, fps or duration');
const mime={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.css':'text/css','.png':'image/png','.woff2':'font/woff2'};
const server=createServer(async(req,res)=>{try{const url=new URL(req.url,'http://localhost');const path=resolve(root,'.'+decodeURIComponent(url.pathname));const rel=relative(root,path);if(rel.startsWith('..')||isAbsolute(rel))throw Error('outside root');const body=await readFile(path);res.writeHead(200,{'Content-Type':mime[extname(path)]||'application/octet-stream'});res.end(body)}catch{res.writeHead(404);res.end()}});
const temp=await mkdtemp(join(tmpdir(),'motion-'));let browser;
function cmd(bin,argv){const r=spawnSync(bin,argv,{stdio:'inherit'});if(r.status!==0)throw Error(bin+' failed: '+(r.error||r.status))}
try{
 await mkdir(dirname(out),{recursive:true});await new Promise((ok,fail)=>{server.once('error',fail);server.listen(0,'127.0.0.1',ok)});
 browser=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:1});page.on('pageerror',e=>console.error(e));
 await page.goto('http://127.0.0.1:'+server.address().port+'/scene/index.html');await page.waitForFunction(()=>window.sceneReady===true,{},{timeout:30000});await page.evaluate(()=>document.fonts.ready);
 for(let i=0;i<frames;i++){await page.evaluate(t=>window.renderAt(t),i/fps);await page.screenshot({path:join(temp,'frame-'+String(i).padStart(6,'0')+'.png')});if(i%60===0)console.log('Frame',i,'/',frames)}
 cmd('ffmpeg',['-hide_banner','-loglevel','error','-y','-framerate',String(fps),'-i',join(temp,'frame-%06d.png'),'-frames:v',String(frames),'-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',out]);
 cmd('python3',[join(root,'verify.py'),out,'--width',String(width),'--height',String(height),'--fps',String(fps),'--frames',String(frames)]);
}finally{if(browser)await browser.close();server.close();await rm(temp,{recursive:true,force:true})}
