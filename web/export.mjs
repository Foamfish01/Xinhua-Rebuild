// Prepare a static directory with only the public assets used by index.html.
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const here=path.dirname(fileURLToPath(import.meta.url));
const dest=path.resolve(here,'../build/site');
const places=JSON.parse(fs.readFileSync(path.join(here,'places.json'),'utf8'));
const names=['index.html','viewer.js','ui.css','three-license.txt','tour.mp4','icon.svg','world/campus.xh'];
for(const {id} of places) {
 if(!/^[a-z0-9-]+$/.test(id))throw new Error('Invalid place ID');
 names.push('art/'+id+'.jpg','world/'+id+'.jpg');
}
for (const name of names){
 const target=path.join(dest,name);
 fs.mkdirSync(path.dirname(target),{recursive:true});
 fs.copyFileSync(path.join(here,name),target);
}
console.log(names.length+' files exported to '+dest);
