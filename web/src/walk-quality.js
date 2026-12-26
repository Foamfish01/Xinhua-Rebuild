// Draw the stationary view at native resolution or supersample low-DPI screens.
// Drop only the pixel budget when sustained camera motion actually misses frames.
export function walkRatio(width,height,dpr,touch,level=0,limit=8192){
 const cap=touch?3400000:8294400;
 const target=touch?Math.min(dpr,2.6):Math.min(2.25,Math.max(dpr,1.42));
 return Math.min(target,Math.sqrt(cap/Math.max(1,width*height)),limit/Math.max(1,width,height))*[1,.83,.68][level];
}
export function motionBudget(resize){
 let last=0,slow=0,level=0,timer=0;
 function clear(){
  clearTimeout(timer);timer=last=slow=level=0;
 }
 function idle(){
  const reduced=level>0;
  clear();
  if(reduced)resize();
 }
 function sample(ms){
  const delta=ms-last;
  if(last&&delta>0&&delta<240){
   slow=delta>39?slow+1:Math.max(0,slow-1);
   if(slow>=9&&level<2){level++;slow=0;resize()}
  }else slow=0;
  last=ms;
  clearTimeout(timer);
  timer=setTimeout(idle,360);
 }
 return {clear,sample,get level(){return level}};
}
