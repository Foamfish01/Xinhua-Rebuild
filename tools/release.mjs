// Clean creator-path metadata only. Run on release copies, never originals.
import fs from 'node:fs';
import z from 'node:zlib';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
function dropImageMetadata(file){
 const a=fs.readFileSync(file);
 if(a.readUInt16BE()!==0xffd8)throw Error('JPEG expected');
 let pos=2,blocks=[a.subarray(0,2)];
 while(pos<a.length){
  const marker=a.readUInt16BE(pos);
  if(marker===0xffda){blocks.push(a.subarray(pos));break}
  const end=pos+2+a.readUInt16BE(pos+2);
  if(!(end>pos&&end<a.length))throw Error('Bad JPEG header');
  if(marker!==0xfffe && marker!==0xffe1)blocks.push(a.subarray(pos,end));
  pos=end;
 }
 const out=Buffer.concat(blocks);
 if(out.length!==a.length)fs.writeFileSync(file,out);
}
for(const dir of ['art','world'])for(const name of fs.readdirSync(root+'/web/'+dir)){
 if(name.endsWith('.jpg'))dropImageMetadata(root+'/web/'+dir+'/'+name);
}
if(process.argv.includes('--images'))process.exit(0);
for(const name of ['Campus','Shenggong']){
 const target=root+'/Unity/Assets/Campus/'+name+'.fbx';
 const data=fs.readFileSync(target);
 const head=data.subarray(0,5200).toString('latin1');
 const matches=head.matchAll(/[A-Za-z]:[\\/][^\x00-\x1f]*?\.blend/g);
 for(const m of matches){
   if(!head.slice(m.index-64,m.index).includes('NativeFile'))throw Error('Unrecognized FBX path');
   const relative='Blender/'+m[0].split(/[\\/]/g).pop();
   const replacement=relative.padStart(m[0].length,' ');
   if(m[0].length!==replacement.length)throw Error('Metadata width');
   data.write(replacement,m.index,'latin1');
 }
 if(data.includes('CodexLocal'))throw Error('Non-portable file');
 fs.writeFileSync(target,data);
}
for(const name of ['XinhuaCampus','Shenggong']){
 const file=root+'/Blender/'+name+'.blend';
 const b=z.zstdDecompressSync(fs.readFileSync(file));
 const prefix=Buffer.from('//\0Users\\');
 let k=b.indexOf(prefix),changed=false;
 while(k>=0){
   let end=b.indexOf(0,k+3);
   if(end<0||end-k>500)throw Error('Unknown workspace field');
   b.fill(0,k+3,end);changed=true;k=b.indexOf(prefix,end);
 }
 if(b.includes('CodexLocal')||b.includes('Users\\')||b.includes('AppData\\'))throw Error('Recorded path detected');
 if(changed){
  const frames=[];
  for(let i=0;i<b.length;i+=1048576)frames.push(z.zstdCompressSync(b.subarray(i,i+1048576)));
  const packed=Buffer.concat(frames);
  if(!b.equals(z.zstdDecompressSync(packed)))throw Error('Invalid compression');
  fs.writeFileSync(file,packed);
 }
}
