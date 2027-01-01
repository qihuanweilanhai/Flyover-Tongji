'use strict'
// Restored SW edition of the V47 eight-view layout. Reads local plates only.
// No render, download, automatic font installation or environment access.
const fs=require('node:fs')
const path=require('node:path')
const {createCanvas,GlobalFonts,loadImage}=require('@napi-rs/canvas')
const sharp=require('sharp')
const plates=path.join(__dirname,'plates')
const files=path.join(__dirname,'out')
const penpath=path.join(__dirname,'title.png')
const fontpath=path.join(__dirname,'kaishu.ttf')
const pics={1:'central',4:'avenue44',6:'jade',8:'hall',9:'axis',10:'v626',11:'lights',12:'school2'}
const targets={
 1:[.50,.328,.53],4:[.50,.53,.97],6:[.492,.63,.764],8:[.50,.605,.79],
 9:[.50,.638,.721],10:[.5104,.656,.650],11:[.5,.554,.842],12:[.5,.482,.843]
}
let W,H=1440,L=1.5,ctx,cv,wide,pen,bit={},used=[]
const caption='风从四平路来'
const ivory='#faf6ec'
const letter=(()=>{
let x,pen;const L=1.5
function rect(x0,y0,w,h,c){x.fillStyle=c;x.fillRect(x0,y0,w,h)}
function ramp(a,b,stops){
 const g=x.createLinearGradient(0,a,0,b)
 for(let [p,c] of stops)g.addColorStop(p,c)
 rect(0,0,W,H,g)
}
function bloom(cx,cy,rx,ry,fill){
 x.save();x.translate(cx,cy);x.scale(rx,ry)
 const g=x.createRadialGradient(0,0,0,0,0,1)
 for(let [q,c]of fill)g.addColorStop(q,c)
 rect(-1,-1,2,2,g);x.restore()
}
function type(t,cx,cy,size,space,color,weight=500,font='Wen'){
 x.save();x.font=weight+' '+size+'px "'+font+'"'
 const a=Array.from(t),len=a.reduce((v,k)=>v+x.measureText(k).width,0)+space*(a.length-1)
 const m=x.measureText(t),y=cy+(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2
 let left=cx-len/2;x.fillStyle=color
 for(let c of a){x.fillText(c,left,y);left+=x.measureText(c).width+space}
 x.restore()
}
function seal(cx,cy,m){
 x.save();x.translate(cx,cy);x.rotate(-.024)
 rect(-m*.58,-m*1.11,m*1.16,m*2.22,'#aa3921')
 type('四',0,-m*.47,m*.89,0,'#fffcec',700)
 type('平',0,m*.49,m*.89,0,'#fffcec',700)
 x.restore()
}
function write(o){
 let {cy=707,sz=805,cx=540,ink='#fffbed',tone='#fff1ce',angle=-.07,mark=true,sub='',gap=11,fs=38,q=151,shade=.2}=o
 const rate=sz/805, center=mark?cx-33*rate:cx
 if(shade>0)bloom(cx,cy+24,760,400,[[0,'rgba(10,14,23,'+shade+')'],[.56,'rgba(8,12,17,'+shade*.71+')'],[1,'rgba(9,16,20,0)']])
 if(o.halo)bloom(cx,cy,710,303,[[0,'#fff9ed51'],[.62,'#fff9ed5a'],[1,'#fff9ed00']])
 if(o.subtitleShade)bloom(cx,cy+q*rate,346,112,[[0,'#080d195e'],[.66,'#11172535'],[1,'#11172500']])
 const glyph=createCanvas(pen.width,pen.height),p=glyph.getContext('2d')
 p.drawImage(pen,0,0);p.globalCompositeOperation='source-in';p.fillStyle=ink;p.fillRect(0,0,pen.width,pen.height)
 x.save()
 if(!o.dark){x.shadowColor='rgba(9,12,15,.52)';x.shadowBlur=14*L;x.shadowOffsetY=L*2.5}
 else if(o.halo){x.shadowColor='rgba(255,249,236,.79)';x.shadowBlur=12*L}
 const hh=Math.round(sz*pen.height/pen.width*1.07)
 x.save();x.translate(center,cy);x.rotate(angle);x.drawImage(glyph,-sz/2,-hh/2,sz,hh);x.restore()
 if(sub){
   x.shadowBlur=L*7;x.shadowOffsetY=1.5*L
   if(o.dark){x.shadowColor='rgba(255,250,240,.98)';x.shadowOffsetY=0;x.shadowBlur=L*8}
   type(sub,cx+1,cy+q*rate,fs,gap,tone,500)
 }
 x.restore()
 if(mark)seal(center+416*rate,cy+2,38*rate)
}
function letter(page,art,options){
 x=page.getContext('2d')
 pen=art
 x.save()
 try{write(options)}finally{x.restore()}
}
return letter
})()
sharp.concurrency(2);sharp.cache(false)
function box(x,y,w,h,c){ctx.fillStyle=c;ctx.fillRect(x,y,w,h)}
function ramp(x,y,w,h,stops,hor=false){
 const g=ctx.createLinearGradient(x,y,hor?x+w:x,hor?y:y+h)
 stops.forEach(([p,c])=>g.addColorStop(p,c));box(x,y,w,h,g)
}
function title(y,sz,o={}){
 let fs=Math.min(wide?48:40,sz*.055)
 const opt={cx:W/2,cy:y,sz,sub:caption,fs,gap:fs*.293,q:160,shade:.34,subtitleShade:true,...o}
 letter(cv,pen,opt)
}
function frame(wide_,paper=ivory){
 wide=wide_;W=wide?1920:1080
 cv=createCanvas(W*L,H*L);ctx=cv.getContext('2d')
 ctx.scale(L,L);ctx.imageSmoothingQuality='high';ctx.imageSmoothingEnabled=true
 box(0,0,W,H,paper);used=[]
}
// Position the subject of each still within the polygon without stretching.
function region(id,points,opt={}){
 used.push(id)
 const xs=points.map(p=>p[0]),ys=points.map(p=>p[1])
 const x=Math.min(...xs),y=Math.min(...ys),w=Math.max(...xs)-x,h=Math.max(...ys)-y
 const [fx,fy,dh]=targets[id]
 const src=bit[id],sw=src.width,sh=src.height,ratio=w/h
 const vh=Math.min(sh*(opt.h||dh),sw/ratio),vw=vh*ratio
 const mx=(opt.x||fx)*sw,my=(opt.y||fy)*sh
 const cutx=Math.max(0,Math.min(sw-vw,mx-vw*(opt.tx||.5)))
 const cuty=Math.max(0,Math.min(sh-vh,my-vh*(opt.ty||.5)))
 ctx.save()
 ctx.beginPath();ctx.moveTo(...points[0]);for(let i=1;i<points.length;i++)ctx.lineTo(...points[i])
 ctx.closePath();ctx.clip()
 ctx.drawImage(src,cutx,cuty,vw,vh,x-.26,y-.26,w+.52,h+.52)
 if(opt.grad)ramp(x,y,w,h,opt.grad)
 if(opt.scrim)box(x,y,w,h,opt.scrim)
 ctx.restore()
}
function photo(k,x,y,w,h,o={}){region(k,[[x,y],[x+w,y],[x+w,y+h],[x,y+h]],o)}
function row(ids,widths,y,h,g,x=0,w=W,custom={}){
 let off=x
 ids.forEach((id,i)=>{let t=(w-g*(ids.length-1))*widths[i];photo(id,off,y,t,h,custom[id]);off+=t+g})
}
function southwest(){
 const g=5.333,top=wide?300:327,bot=wide?1110:1070
 row([4,1,12],[.305,.39,.305],0,top-g,g,0,W,{1:{h:.556,y:.329},4:{h:wide?.831:.928,y:wide?.57:.525},12:wide?{x:.691,h:.58,y:.477}:{x:.691,h:.772,y:.485}})
 photo(9,0,top,W,bot-top,{h:wide?.766:.915,y:wide?.595:.517,
  grad:[[0,'#25160834'],[.36,'#0b121d46'],[.74,'#1c0b0900'],[1,'#06071313']]})
 row([6,10,8,11],[.263,.211,.263,.263],bot+g,H-bot-g,g)
 title(top+(wide?233:225),wide?892:740,{q:150,shade:.43})
}

async function main(){
 const inputs=[penpath,fontpath,...Object.values(pics).map(stem=>path.join(plates,stem+'.png'))]
 const missing=inputs.filter(f=>!fs.existsSync(f))
 if(missing.length)throw Error('缺少输入文件 '+missing.map(f=>path.relative(__dirname,f)).join(', '))
 if(!GlobalFonts.registerFromPath(fontpath,'Wen'))throw Error('无法读取 LXGW WenKai')
 pen=await loadImage(penpath)
 for(const [key,stem] of Object.entries(pics)){
   let raw=sharp(path.join(plates,stem+'.png'))
   if(key==='10')raw=raw.modulate({saturation:1.17}).linear(1.096,-11.1)
   if(key==='12')raw=raw.modulate({saturation:1.055}).linear(1.025,-1.0)
   if(key==='11')raw=raw.modulate({saturation:1.06,brightness:1.07})
   bit[key]=await loadImage(await raw.png({compressionLevel:1}).toBuffer())
 }
 fs.mkdirSync(files,{recursive:true})
 for(const isWide of [false,true]){
   frame(isWide);southwest()
   if(![1,4,6,8,9,10,11,12].every(k=>used.includes(k))||used.length!==8)throw Error('底图数量错误')
   const base='SW-'+(isWide?'4x3':'3x4')+'.jpg'
   const asset=sharp(cv.toBuffer('image/png'))
   await asset.clone().jpeg({quality:96,chromaSubsampling:'4:4:4',optimiseCoding:true}).toFile(path.join(files,'JB-'+base))
   await asset.resize(isWide?1080:810).jpeg({quality:92,chromaSubsampling:'4:4:4'}).toFile(path.join(files,'thumb-'+base))
 }
}
if(require.main===module)main().catch(e=>{console.error(e.message);process.exitCode=1})
