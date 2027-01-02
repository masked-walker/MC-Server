// Original low-resolution landscape. A fixed seed keeps the view stable on tab changes.
function paintScene(canvas) {
  const ctx = canvas.getContext('2d')
  const w = canvas.width = 500, h = canvas.height = 112
  let seed = 171
  const random = () => (seed = seed * 16807 % 2147483647) / 2147483647
  const rect = (x,y,a,b,c) => {
    ctx.fillStyle = c
    ctx.fillRect(Math.floor(x),Math.floor(y),Math.ceil(a),Math.ceil(b))
  }
  const sky = ctx.createLinearGradient(0,0,0,80)
  ;['#425785','#9983a0','#ec9992','#ffbd84','#ffe69b'].forEach((c,i) => sky.addColorStop(i/4,c))
  rect(0,0,w,h,sky)
  const sun = 336
  const glow = ctx.createRadialGradient(sun,45,8,sun,45,93)
  glow.addColorStop(0,'#ffdf8f')
  glow.addColorStop(1,'#ff925000')
  rect(0,0,w,85,glow)
  for(let i=0;i<37;i++){
    const x = random()*w, y = random()*40
    for(let j=0;j<4;j++) rect(x+random()*32,y+random()*4,5+random()*25,1+random()*2,
      j===3?'#ffcf9e88':'#ffc6b052')
  }
  rect(sun-8,36,16,16,'#fffad3')
  rect(sun-18,49,22,1,'#ffe19e')
  function ridge(base,scale,color,shade) {
    let noise = 0
    for(let x=0;x<w;x+=2){
      noise = .82*noise+random()*4-2
      const y = base + scale*(Math.sin(x/17+base)+.53*Math.sin(x/8+scale)) + noise
      rect(x,y,2,90-y,color)
      if (Math.cos(x/17+base)>0) rect(x,y,2,random()*9+2,shade)
    }
  }
  ridge(53,8,'#b17583','#f0a087')
  ridge(62,8,'#765d7b','#9e6c83')
  ridge(66,6,'#464f71','#61597a')
  const lake = ctx.createLinearGradient(0,74,0,112)
  lake.addColorStop(0,'#ffb286')
  lake.addColorStop(.38,'#a57b8b')
  lake.addColorStop(1,'#374768')
  rect(0,74,w,38,lake)
  for(let i=0;i<450;i++){
    const x = random()*w, y = 74+random()*38
    rect(x,y,random()*17+1,1,random()>.5?'#715c803d':'#ffcc8e55')
    if(i%4===0) rect(sun-7+(random()-.5)*(y-58),y,random()*13,1,'#ffe5a088')
  }
  function pine(x,y,s,colors) {
    const [dark,mid,light] = colors
    rect(x-s,y-14*s,2*s,14*s,dark)
    for(let k=3;k>=0;k--){
      const level=y-(16-k*3)*s
      for(let i=0;i<3;i++){
        const r=(1+k*.65+i*.8)*s
        rect(x-r,level+i*s,r*2,2*s,dark)
        rect(x-r,level+i*s,r*.9,s,mid)
        rect(x-r,level+i*s,s,s,light)
      }
      for(let i=0;i<k*2;i++) rect(x+(random()-.5)*7*s,level+3*s,s,s*random()*2,dark)
    }
  }
  for(let x=0;x<w;x+=3){
    const y=77+Math.sin(x/24)*2
    pine(x,y,.26+random()*.45,['#333f59','#41475b','#59516b'])
    rect(x,y-2,3,3,'#38384b')
  }
  function bank(start,end,base,step,colors){
    for(let x=start;x<end;x+=4){
      const y=base+Math.floor((x-start)/step)*3+Math.floor(random()*2)
      rect(x,y,4,h-y,colors[0])
      rect(x,y,4,3,colors[1])
      rect(x,y,4,1,colors[2])
      if(random()>.55)rect(x+1,y-2,1,2,colors[1])
      if(random()>.5)rect(x,y+4+random()*6,3,2,colors[1])
    }
  }
  const forest=['#182d3b','#20444b','#3a6461']
  for(let x=3;x<307;x+=6) pine(x,87,random()*1.7+(308-x)/100,forest)
  bank(0,314,55,24,forest)
  for(let x=372;x<510;x+=5) pine(x,85,random()*2.4+(x-360)/50,forest)
  bank(368,510,101,-14,['#293338','#40564b','#cf994b'])
  // A timber cabin, stepped roof, stone chimney and lanterns.
  rect(397,68,56,20,'#633b32')
  for(let y=69;y<88;y+=3) rect(397,y,56,1,'#a96038')
  for(const x of [397,416,434,448]) rect(x,67,4,21,'#392835')
  rect(435,48,6,18,'#433445')
  rect(434,47,8,2,'#35293b')
  for(let i=0;i<7;i++) rect(436+i*1.5,43-i*3,4+i,3,'#ffe0ca55')
  for(let i=0;i<9;i++){
    rect(409-i*2,53+i*2,29+i*4,3,'#372635')
    rect(409-i*2,53+i*2,29,1,'#c0673b')
    rect(439-i*2,53+i*2,4*i,2,'#7a4334')
  }
  rect(393,71,64,2,'#352536')
  for(const x of [403,424,440]){
    rect(x-1,74,9,9,'#392333')
    rect(x,75,7,7,'#ffb440')
    rect(x+1,75,5,5,'#ffed85')
    rect(x+3,75,1,7,'#ab5329')
    rect(x,78,7,1,'#ab5329')
  }
  rect(419,74,5,14,'#3f2a2a')
  rect(394,87,61,3,'#282334')
  for(let x=379;x<476;x+=3) rect(x,90+random()*5,3,1,random()>.5?'#92733f':'#43553d')
  const front=['#0d1b28','#153132','#275247']
  for(const [x,y,s] of [[232,90,4.8],[266,94,3],[286,101,1.9],[377,101,1.85],[462,96,3.6],[490,96,5.7],[506,100,4]]) pine(x,y,s,front)
  bank(0,323,74,28,front)
  bank(393,505,112,-15,front)
}

const pixels = {
  grass: ['......gg....','.gggggggggg.','gGGggGGGgGGg','GggGgGggGggg','bGggbggbGgbb','bbgbBgbbbgbB','BbbbbbbBbbbd','bbbBbbdbbBbd','bBbbdbbbbdbd','bbdbbbdbbbdd','dddddddddddd'],
  chest: ['............','.bbbbbbbbbb.','byyyyyyyyyyb','byyyyyyyyyyb','bggggwwggggb','dddddwwddddd','byyyywwyyyyb','byyyyyyyyyyb','byyyyyyyyyyb','bBBBBBBBBBBb','.dddddddddd.'],
  sword: ['.........ww.','........waw.','.......wacw.','......wacw..','.....wacw...','.y..wacw....','..ywacw.....','...ycw......','..bbyy......','.bb..yy.....','y....... ...'],
  gem: ['............','...aaaaaa...','..awwwwwwa..','.awaAAaaAAa.','awAaAAAAaAAc','aawwwwwwwaac','.caaAAaAAac.','..caaAaAac..','...caaaaa...','....caaa....','.....cc.....'],
  head: ['.bbbbbbbbbb.','.bBbbbbBbBb.','.bbBbbbbbBb.','.bBssssssss.','.bsssSsssss.','.sswwsswwss.','.sswcsscwss.','.ssssSSssss.','.ssbSssSbbs.','.ssbbbbbbss.','.ssssssssss.'],
  block: ['............','..pppppppp..','.pPPPPPPPPp.','.pPppppppPp.','.pPpwwwwpPp.','.pPpwppwpPp.','.pPpwwwwpPp.','.pPppppppPp.','.pPPPPPPPPp.','..pppppppp..','............'],
  heart: ['............','..rrr..rrr..','.rwwrrrrrrR.','rwwrrrrrrrRR','rwrrrrrrrrRR','RrrrrrrrrRRR','.RrrrrrrRRR.','..RrrrrRRR..','...RrrRRR...','....RRRR....','.....RR.....']
}

function pixel(name) {
  const colors = {g:'#60af44',G:'#afe654',b:'#754632',B:'#ac6943',d:'#422e2b',y:'#f7af39',
    w:'#ecfff6',a:'#47e4de',A:'#23bcbc',c:'#267899',s:'#e99e68',S:'#bf6744',p:'#8052bd',P:'#d598ff',
    r:'#ff6264',R:'#ae3145'}
  const paths = {}
  pixels[name].forEach((row,y) => [...row].forEach((key,x) => {
    if(colors[key]) paths[key] = (paths[key] || '') + `M${x} ${y}h1v1h-1z`
  }))
  return `<svg class="pixel" viewBox="0 0 12 11" shape-rendering="crispEdges" aria-hidden="true">${
    Object.entries(paths).map(([k,d])=>`<path fill="${colors[k]}" d="${d}"/>`).join('')}</svg>`
}
