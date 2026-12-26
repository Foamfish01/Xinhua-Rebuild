// Prepare a static directory with only the public assets used by index.html.
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const here=path.dirname(fileURLToPath(import.meta.url));
const dest=path.resolve(here,'../build/site');
const places=JSON.parse(fs.readFileSync(path.join(here,'places.json'),'utf8'));
const names=['index.html','viewer.js','ui.css','three-license.txt','tour.mp4','icon.svg','art/school-header.png','world/campus.xh','world/detail.png','world/agx.rgb','world/floor.webp','world/walls.webp','world/daylight.webp'];
for(const {id} of places) {
 if(!/^[a-z0-9-]+$/.test(id))throw new Error('Invalid place ID');
 names.push('art/'+id+'.jpg','world/'+id+'.jpg');
}
for (const name of names){
 const target=path.join(dest,name);
 fs.mkdirSync(path.dirname(target),{recursive:true});
 const source=path.join(here,name);
 if(/\.(html|css|txt)$/.test(name))fs.writeFileSync(target,fs.readFileSync(source,'utf8').replaceAll('\r\n','\n'));
 else fs.copyFileSync(source,target);
}
// Refresh the app shell on deploy. Invalidate the large walk download only
// when the data itself changes, independent of CSS or interaction changes.
const digest=files=>{
 const hash=createHash('sha256');
 for(const file of files)hash.update(fs.readFileSync(path.join(dest,file)));
 return hash.digest('hex').slice(0,12);
};
const light=digest(names.filter(name=>/\.(xh|webp|rgb)$/.test(name)||name==='world/detail.png'));
const views=digest(names.filter(name=>name.endsWith('.jpg')));
const index=path.join(dest,'index.html');
fs.writeFileSync(index,fs.readFileSync(index,'utf8')
 .replace('src="viewer.js"',`src="viewer.js?v=${digest(['viewer.js'])}&amp;light=${light}&amp;views=${views}"`)
 .replaceAll(/art\/[a-z0-9-]+\.jpg/g,name=>name+'?v='+views)
 .replaceAll('tour.mp4','tour.mp4?v='+digest(['tour.mp4']))
 .replace('href="ui.css"',`href="ui.css?v=${digest(['ui.css'])}"`));
console.log(names.length+' files exported to '+dest);
