const $ = selector => document.querySelector(selector)
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({
  '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'
})[c])
const shapes = {
  layers:'M12 3 2 8l10 5 10-5z M2 12l10 5 10-5 M2 16l10 5 10-5',
  plus:'M5 12h14M12 5v14', power:'M12 2v10M7 5a9 9 0 1 0 10 0',
  refresh:'M20 11a8 8 0 1 0-2 7M20 4v7h-7',menu:'M3 6h18M3 12h18M3 18h18',
  settings:'M4 6h8m4 0h4M4 12h2m4 0h10M4 18h10m4 0h2 M16 6a2 2 0 1 1-4 0 2 2 0 1 1 4 0 M10 12a2 2 0 1 1-4 0 2 2 0 1 1 4 0 M18 18a2 2 0 1 1-4 0 2 2 0 1 1 4 0',
  home:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  mods:'M12 2 3 7v10l9 5 9-5V7z M3 7l9 5 9-5M12 12v10M7.5 4.5l9 5',
  config:'M5 3h10l4 4v14H5zM14 3v6h5M9 13h6M9 17h4',
  code:'M7 7 2 12l5 5M17 7l5 5-5 5M14 4l-4 16',
  logs:'M3 4h18v16H3z M7 9l3 3-3 3M13 15h4',
  arrow:'M4 12h15M13 6l6 6-6 6', back:'M20 12H5M11 6l-6 6 6 6',
  java:'M4 9h13v6a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z M17 10h2a3 3 0 0 1 0 6h-2 M7 2v3m4-3v3m4-3v3',
  play:'M6 4v16l14-8z',stop:'M5 5h14v14H5z', search:'M19 19l-4-4 M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0',
  upload:'M12 16V3m-5 5 5-5 5 5M4 14v6h16v-6',
  download:'M12 3v13m-5-5 5 5 5-5M4 14v6h16v-6',
  trash:'M3 6h18M9 6V3h6v3M5 6l1 15h12l1-15M10 10v7m4-7v7',
  close:'M6 6l12 12M6 18 18 6', copy:'M8 8h12v13H8z M4 15H3V3h12v1',
  check:'M4 13l5 5L20 6', send:'M3 3l19 9-19 9 3-9zM6 12h16'
}
const icon = name => `<svg class="icon" viewBox="0 0 24 24" fill="${['play','stop'].includes(name)?'currentColor':'none'}" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${shapes[name]}"/></svg>`
document.querySelectorAll('[data-icon]').forEach(el => el.innerHTML = icon(el.dataset.icon))
const tabs = {home:'服务器概览', mods:'模组管理', config:'配置文件', code:'代码浏览', logs:'日志控制台'}
const states = {stopped:'未启动', starting:'启动中', running:'运行中', stopping:'保存并关闭中', failed:'异常退出'}
const active = () => ['starting','running','stopping'].includes(current.state)
const option = (v,label,chosen) => `<option value="${esc(v)}" ${chosen?'selected':''}>${esc(label)}</option>`
const btn = (action, label, symbol='', cls='', attrs='') =>
  `<button type="button" data-action="${action}" class="${cls}" ${attrs}>${symbol?icon(symbol):''}${label}</button>`
const empty = message => `<div class="empty">${esc(message)}</div>`
const search = (id,placeholder) => `<label class="search">${icon('search')}<input type="search" id="${id}" placeholder="${placeholder}"></label>`
const size = n => n>=1048576 ? (n/1048576).toFixed(1)+' MB' : Math.ceil(n/1024)+' KB'
const nice = mod => mod.name.replace(/\.jar(\.disabled)?$/i,'')
const modArt = i => pixel(['sword','gem','grass','heart','block','chest'][i%6])
const modal = $('#modal')
let items=[], versions=[], current, tab='home', currentFile, archive, logs='', targetLog='', modFilter='all'
let revision=0, toastTimer, polling=false, busy=false

function toast(text, error=false) {
  clearTimeout(toastTimer)
  $('#toast').textContent = text
  $('#toast').className = error?'error':''
  $('#toast').hidden = false
  toastTimer = setTimeout(()=>$('#toast').hidden=true,error?6500:3300)
}

async function api(action, args={}, file) {
  const data = {key:current?.key,...args}
  const headers = {'X-MineDeck': $('meta[name=session]').content,
    'Content-Type':file?'application/octet-stream':'application/json'}
  if(file) {
    if(action==='preview-zip'||action==='preview-world'){
      if(file.size>4*1024**3) throw Error('ZIP 不得超过 4 GiB。')
      if(action==='preview-world')headers['X-Details']=encodeURIComponent(JSON.stringify(data))
    }else{
      if(file.size>512*1024*1024) throw Error('单个文件不得超过 512 MiB。')
      headers['X-Details'] = encodeURIComponent(JSON.stringify(data))
    }
  }
  const res = await fetch('/api/'+action, {method:'POST',headers,body:file||JSON.stringify(data)})
  const result = await res.json()
  if(!res.ok) throw Error(result.error || '操作失败')
  return result
}

function sidebar() {
  const version = current?.version
  $('#version').innerHTML = [...new Set(items.map(i=>i.version))].map(v=>option(v,'Minecraft '+v,v===version)).join('')
  for (const pack of [false,true]) {
    const rows = items.filter(i=>i.version===version && i.pack===pack)
    $(pack?'#packs':'#servers').innerHTML = rows.map((i,n) =>
      btn('select', `${pixel(pack?'chest':n%2?'block':'grass')}<span>${esc(i.label)}</span>`, '',
        'instance '+(current.key===i.key?'selected':''),`data-key="${esc(i.key)}" title="${esc(i.key)}"`)).join('')
        || `<p class="hint">${pack?'未发现客户端包':'暂无服务器'}</p>`
  }
  $('#settings').hidden = !current || current.pack
  $('#nav').innerHTML = Object.entries(tabs).filter(([key])=>!current?.pack || !['logs','home'].includes(key))
    .map(([key,label])=>btn('tab',label,key,tab===key?'selected':'',`data-tab="${key}"`)).join('')
}

function canLeave() {
  return !$('#editor') || !currentFile?.editable ||
    $('#editor').value === currentFile.initial || confirm('有尚未保存的修改，确定放弃吗？')
}
window.onbeforeunload = e => {
  if($('#editor') && currentFile?.editable && $('#editor').value!==currentFile.initial) {
    e.preventDefault()
    e.returnValue=''
  }
}

async function refresh(key=current?.key, page=tab) {
  const list = await api('list')
  items = list.items
  versions = list.versions
  const item = items.find(i=>i.key===key) || items[0]
  if(!item) {
    current=null
    sidebar()
    $('#view').innerHTML = empty('还未发现服务器，可从整合包 ZIP 或服务端 JAR 创建。')+btn('new','新建服务器','plus','primary')
    return
  }
  await select(item.key,page)
}

async function select(key, page='home') {
  const item = await api('detail',{key})
  current=item
  localStorage.setItem('mine.active',key)
  document.body.classList.remove('open')
  await navigate(item.pack && ['home','logs'].includes(page)?'mods':page)
}

async function navigate(page) {
  revision++
  tab=page
  archive=currentFile=null
  targetLog=logs=''
  modFilter='all'
  sidebar()
  const view=$('#view')
  view.innerHTML=''
  if(!current) return
  document.title=`${current.label} · MineDeck`
  if(page==='home') home()
  if(page==='mods') mods()
  if(page==='logs') await consolePage()
  if(page==='config'||page==='code') await filePage()
  if(page==='home'||page==='logs') await poll()
}

function startBtn(){
  const running = active()
  return btn(running?'stop':'start',running?'停止服务器':'启动服务器',running?'stop':'play',
    running?'danger':'primary',current.state==='stopping'?'disabled':'')
}
function statusBadge(){
  return `<span class="badge ${current.state}"><i class="dot"></i>${states[current.state]}</span>`
}
function home(){
  const c=current.config
  const enabled=current.mods.filter(m=>m.enabled).sort((a,b)=>b.size-a.size)
  const runtime=c.runtime.startsWith('@')?c.runtime.split('/').at(-2):c.runtime.replace(/\.jar$/i,'')
  const title=runtime.replace(/^forge-[\d.]+-/i,'Forge ')
  const stats=[
    ['chest','启用模组',enabled.length,`/ ${current.mods.length}`,'mods'],
    ['head','玩家上限',c.players,'人','config'],['gem','内存上限',c.maximum,'GiB','settings'],
    ['block','服务端口',c.port,'','copy']
  ]
  $('#view').innerHTML=`
    <section class="hero">
      <canvas id="scene" aria-hidden="true"></canvas>
      <div class="hero-content">
        <div id="badge">${statusBadge()}</div>
        <h1 title="${esc(current.name)}">${esc(current.name)}</h1>
        <div class="meta">${icon('mods')} Minecraft ${esc(current.version)}<i></i>${esc(title||'未选择入口')}<i></i>${icon('java')} Java ${c.java}</div>
        <div class="row"><span id="start">${startBtn()}</span>${btn('settings','启动设置','settings','glass')}</div>
      </div>
    </section>
    <div class="stats">${stats.map(([sprite,label,value,unit,action])=>
      btn(action,`<span class="sprite ${sprite}">${pixel(sprite)}</span>
      <span>${label}<strong>${esc(value)} <small>${unit}</small>${action==='copy'?icon('copy'):''}</strong></span>`,'','stat',
      action==='copy'?'title="复制本机连接地址"':'')).join('')}</div>
    <div class="grid">
      <section class="panel terminal">
        <div class="panel-title">${icon('logs')}<h3>服务器日志</h3><small id="origin"></small>${btn('logs','查看全部','arrow','link')}</div>
        <pre id="log" class="preview"></pre>
      </section>
      <section class="panel">
        <div class="panel-title">${icon('mods')}<h3>模组速览</h3>${btn('mods','管理模组','arrow','link')}</div>
        <div class="quick">${enabled.slice(0,5).map((mod,i)=>btn('inspect',
          `${modArt(i)}<span>${esc(nice(mod))}</span><small>${size(mod.size)}</small>`,'','quick-item',
          `data-index="${current.mods.indexOf(mod)}" title="查看 ${esc(mod.name)}"`)).join('') || empty('暂无启用模组')}</div>
      </section>
    </div>
    <section class="panel world-reset">
      <div><h3>世界存档</h3><p id="worldNote">停服后可导入或导出 ZIP。导入和清档前会自动备份现有世界。</p></div>
      <div class="row world-actions">
        ${btn('export-world','导出存档','download','',active()?'disabled':'')}
        ${btn('import-world','导入存档','upload','',active()?'disabled':'')}
        ${btn('reset-world','一键清档','trash','reset-btn',active()?'disabled':'')}
      </div>
    </section>`
  paintScene($('#scene'))
}

function heading(title,sub,actions=''){
  return `<div class="heading"><div><h2>${esc(title)}</h2><p>${esc(sub)}</p></div>${actions}</div>`
}
function mods(){
  const label=current.pack?'客户端整合包 · '+current.label:'服务器 · '+current.name
  $('#view').innerHTML=heading('模组管理',label+'　/　'+current.key+(current.pack?'（不会同步到服务器）':''),
    btn('add','添加模组','plus','primary'))+
    `<section class="panel"><div class="bar"><div class="segmented" id="filters"></div>
      ${search('modSearch','搜索模组名称')}</div><div id="mods"></div></section>`
  $('#modSearch').oninput=drawMods
  drawMods()
}
function drawMods(){
  const list=current.mods, on=list.filter(m=>m.enabled).length
  $('#filters').innerHTML=[['all','全部',list.length],['on','已启用',on],['off','已禁用',list.length-on]]
    .map(([key,text,count])=>btn('filter',text+' '+count,'',key===modFilter?'chosen':'',`data-filter="${key}"`)).join('')
  const q=$('#modSearch').value.toLowerCase()
  $('#mods').innerHTML=list.map((m,i)=>{
    if(!m.name.toLowerCase().includes(q) || (modFilter!=='all' && m.enabled!==(modFilter==='on')))return ''
    return `<div class="mod-row" data-index="${i}">${modArt(i)}<div class="name"><b>${esc(nice(m))}</b>
      <small>${esc(m.path.split('/')[0])} · ${size(m.size)}</small></div>
      <button data-action="toggle" class="toggle ${m.enabled?'on':''}" aria-pressed="${m.enabled}" title="点击${m.enabled?'禁用':'启用'}">${m.enabled?'已启用':'已禁用'}<i></i></button>
      ${btn('inspect','查看','code','subtle')}${btn('replace','替换','','subtle')}${btn('delete','','trash','icon-btn red','title="删除模组"')}</div>`
  }).join('') || empty('没有符合条件的模组')
}

function browserLayout(title,sub,actions=''){
  $('#view').innerHTML=heading(title,sub,actions)+`
    <section class="panel browser">
      <div class="tree">${search('find','筛选文件路径')}<div id="paths"></div></div>
      <div class="reader"><div class="panel-title"><b id="filename">选择文件</b><span id="fileActions"></span></div>
        <textarea id="editor" spellcheck="false" aria-label="文件内容" readonly></textarea></div>
    </section>`
}
async function filePage(preferred){
  browserLayout(tabs[tab],current.key+(tab==='code'?' · 脚本、资源与共享源码（JAR 内只读）':' · 修改前自动备份'),
    btn('new-file','新建文件','plus','primary'))
  const {files}=await api('files',{group:tab})
  await paths(files,preferred)
}
function newFile(){
  const dirs=tab==='config'?['config']:['scripts','kubejs','resources','structures','resourcepacks','shaderpacks']
  form('新建文本文件',`
    <label>目录<select name="folder">${dirs.map(dir=>option(dir,dir)).join('')}</select></label>
    ${field('文件名（可包含子目录）','name','',`placeholder="例如 ${tab==='config'?'custom.cfg':'recipes.zs'}"`)}
    <p>只在当前实例下创建文件，不会覆盖已有内容。</p>`,'创建',async data=>{
    const path=data.folder+'/'+data.name.trim().replaceAll('\\','/')
    await api('create-file',{group:tab,path})
    await filePage(path)
    $('#editor').focus()
  })
}
async function removeFile(){
  if(!confirm(`删除 ${currentFile.path}？原文件将保留在 .minedeck/backups。`))return
  await api('save',{group:tab,path:currentFile.path,revision:currentFile.revision,remove:true})
  currentFile=null
  await filePage()
  toast('已移至备份目录')
}
async function inspect(index){
  const mod=current.mods[index]
  await openArchive('mods',mod.path)
}
async function openArchive(group,path){
  const data=await api('jar',{group,path})
  revision++
  currentFile=null
  archive={group,path}
  tab='code'
  sidebar()
  browserLayout(path.split('/').pop(),'JAR 只读浏览 · .java 显示源码，.class 显示 javap 字节码',
    btn(group,'返回'+tabs[group],'back'))
  const first=data.files.find(f=>/^(mcmod\.info|fabric\.mod\.json|META-INF\/mods\.toml)$/i.test(f))
  await paths(data.files,first)
}
async function paths(files,preferred){
  const draw=()=>{
    const q=$('#find').value.toLowerCase()
    $('#paths').innerHTML=files.filter(f=>f.toLowerCase().includes(q)).map(f=>
      btn('file',`<span>${esc(f.split('/').pop())}<small>${esc(f.slice(0,f.lastIndexOf('/')+1))}</small></span>`,
        'config',currentFile?.path===f?'selected':'',`data-path="${esc(f)}" title="${esc(f)}"`)).join('') || empty('没有文件')
  }
  $('#find').oninput=draw
  draw()
  const first=preferred||files.find(f=>!f.endsWith('.jar'))||files[0]
  if(first)await openFile(first)
}
async function openFile(path){
  if(!archive && path.endsWith('.jar')) return openArchive(tab,path)
  const data=archive ? await api('jar',{...archive,member:path}) : await api('read',{group:tab,path})
  $('#filename').textContent=path
  $('#filename').title=path
  $('#editor').value=data.text
  $('#editor').readOnly=!data.editable
  $('#editor').scrollTop=0
  currentFile={path,...data,initial:$('#editor').value}
  $('#fileActions').innerHTML=data.editable?
    (data.removable?btn('remove-file','','trash','icon-btn red','title="删除文件"'):'')+
      btn('save','保存','check','primary compact'):'只读'
  if(data.names && Object.keys(data.names).length) toggleNames()
  document.querySelectorAll('#paths button').forEach(el=>el.classList.toggle('selected',el.dataset.path===path))
}
function toggleNames(){
  const file=currentFile, editor=$('#editor'), top=editor.scrollTop
  file.showNames=!file.showNames
  editor.value=file.showNames?file.text.replace(/\b(?:field|func)_\d+_\w*\b/g,
    name=>file.names[name]?`${file.names[name]} /* ${name} */`:name):file.text
  editor.scrollTop=top
  $('#fileActions').innerHTML=btn('names',file.showNames?'隐藏 MCP 对照':'显示 MCP 对照','','compact')
}
async function save(){
  const text=$('#editor').value
  const {revision}=await api('save',{group:tab,path:currentFile.path,revision:currentFile.revision,text})
  currentFile.initial=text
  currentFile.revision=revision
  current=await api('detail')
  toast('已保存，原文件已备份到 .minedeck/backups')
}

async function consolePage(){
  const {files}=await api('files',{group:'logs'})
  $('#view').innerHTML=heading('日志控制台',current.key,`<span id="start">${startBtn()}</span>`)+`
    <section class="panel terminal full">
      <div class="bar"><select id="logfile">${option('','实时控制台 / latest.log')}${files.sort().reverse().map(f=>option(f,f)).join('')}</select>
      ${search('logSearch','筛选日志')}<label><input id="follow" type="checkbox" checked> 自动滚动</label></div>
      <pre id="log"></pre>
      <form id="console"><span>&gt;</span><input id="command" autocomplete="off" placeholder="服务器未运行" disabled>
      <button class="icon-btn" title="发送命令">${icon('send')}</button></form>
    </section>`
  $('#logSearch').oninput=drawLog
  $('#logfile').onchange=()=>{ targetLog=$('#logfile').value; logs=''; drawLog(); poll().catch(showError) }
  $('#console').onsubmit=async e=>{
    e.preventDefault()
    const field=$('#command')
    if(!field.value.trim() || field.disabled) return
    try {
      await api('command',{command:field.value.trim()})
      field.value=''
      await poll()
    } catch(err){showError(err)}
  }
}
function drawLog(){
  const log=$('#log'), q=$('#logSearch')?.value.toLowerCase()||''
  if(!log) return
  const lines=logs.split('\n').filter(s=>s && s.toLowerCase().includes(q))
  const top=log.scrollTop
  log.innerHTML=lines.slice(tab==='home'?-60:-800).map(line=>{
    const parts=line.match(/^\[([^\]]+)\] \[[^\]]*?(INFO|WARN|ERROR|FATAL|DEBUG|TRACE)\](.*)/)
    if(!parts) return esc(line)
    const message=tab==='home'?parts[3].replace(/^.*?\]: /,''):line
    if(tab==='logs')return esc(message).replace(parts[2],`<b class="${parts[2]}">${parts[2]}</b>`)
    return `<time>${esc(parts[1])}</time> <b class="${parts[2]}">${parts[2]}</b> ${esc(message)}`
  }).join('\n')||empty(q?'未找到匹配日志':'暂无日志，启动服务器后将在这里显示。')
  log.scrollTop=(!$('#follow')||$('#follow').checked)?log.scrollHeight:top
}
async function poll(){
  if(!$('#log') || polling) return
  const page=revision, path=targetLog
  polling=true
  try {
    const result=await api('logs',{path})
    if(page!==revision || path!==targetLog) return
    if(current.state!==result.state){
      current.state=result.state
      $('#start').innerHTML=startBtn()
      if($('#badge'))$('#badge').innerHTML=statusBadge()
      document.querySelectorAll('.world-actions button').forEach(button=>button.disabled=active())
    }
    if($('#origin'))$('#origin').textContent=active()?'实时输出':'最近输出'
    if($('#command')){
      $('#command').disabled=!active()||current.state==='stopping'
      $('#command').placeholder=$('#command').disabled?'面板未运行此服务器':'发送控制台命令，如 list、save-all'
    }
    if(logs!==result.text || !$('#log').innerHTML){
      logs=result.text
      drawLog()
    }
  } finally {polling=false}
}
setInterval(()=>{if(!document.hidden)poll().catch(showError)},2000)

function form(title,html,submit,handler,danger=false){
  $('#body').innerHTML=`<form id="dialogForm"><div class="heading"><h2>${esc(title)}</h2>
    ${btn('close','','close','icon-btn','title="关闭"')}</div>${html}
    <footer>${btn('close','取消')}<button class="${danger?'danger':'primary'}">${submit}</button></footer></form>`
  modal.showModal()
  $('#dialogForm').onsubmit=async e=>{
    e.preventDefault()
    if(busy)return
    busy=true
    const submitter=e.submitter || e.target.querySelector('footer button:last-child')
    submitter.disabled=true
    try {
      await handler(Object.fromEntries(new FormData(e.target)))
      modal.close()
    }catch(err){showError(err)}
    finally{busy=false;submitter.disabled=false}
  }
}
function field(text,name,value,attrs=''){
  return `<label>${text}<input required name="${name}" value="${esc(value)}" ${attrs}></label>`
}
const portField = port => field('服务端口','port',port,'type="number" min="1" max="65535"')
async function exportWorld(){
  const note=$('#worldNote'), previous=note.textContent
  note.textContent='正在打包世界存档，请勿从其他窗口开服…'
  try{
    const result=await api('export-world')
    const link=document.createElement('a')
    link.download=result.filename
    link.href=result.url
    document.body.append(link)
    link.click()
    link.remove()
    note.textContent=`已请求下载 ${result.filename}（${size(result.size)}），请查看浏览器下载记录。`
    note.className=''
  }catch(err){
    note.textContent=previous
    throw err
  }
}
function importWorld(){
  const key=current.key
  let preview
  form('导入存档',`
    <p>目标服务器：${esc(key)}</p>
    <label>Java 版世界 ZIP<input required type="file" id="worldZip" accept=".zip,application/zip"></label>
    <p id="worldPreview" role="status">支持含 level.dat 的世界目录或其内容。ZIP 最大 4 GiB，请先停服。</p>
    <label class="row"><input type="checkbox" name="confirmed" required disabled>我信任此存档，已确认版本和模组匹配，并同意替换目标存档</label>`,
    '确认导入',async data=>{
      if(!preview)throw Error('请先选择存档 ZIP。')
      input.disabled=confirmBox.disabled=true
      submit.textContent='正在导入…'
      try{
        const result=await api('import-world',{key,ticket:preview.ticket,confirmed:data.confirmed==='on'})
        preview=null
        $('#worldNote').className=''
        $('#worldNote').textContent='已导入存档，下次启动生效。'+(result.backup?' 旧存档备份：'+result.backup:'')
        toast('存档导入完成，可启动服务器')
      }finally{
        input.disabled=confirmBox.disabled=false
        submit.textContent='确认导入'
      }
    },true)
  const input=$('#worldZip'), message=$('#worldPreview')
  const submit=$('#dialogForm footer button:last-child'), confirmBox=$('#dialogForm [name=confirmed]')
  submit.disabled=true
  function discard(){
    if(preview)api('discard-zip',{ticket:preview.ticket}).catch(()=>{})
    preview=null
  }
  modal.addEventListener('close',discard,{once:true})
  input.onchange=async()=>{
    discard()
    confirmBox.checked=false
    submit.disabled=confirmBox.disabled=true
    const file=input.files[0]
    message.className=''
    message.textContent=file?'正在上传并检查存档…':'请选择存档 ZIP。'
    if(!file)return
    input.disabled=true
    try{
      preview=await api('preview-world',{key},file)
      if(!modal.open||!input.isConnected)return discard()
      const previous=preview.previous.length?`将备份并替换：${preview.previous.join('、')}。`:'目标尚无存档，将创建新世界目录。'
      message.textContent=`导入至：${preview.folders.join('、')}（${preview.files} 个文件，${size(preview.size)}）\n${previous}不会合并新旧存档。`
      submit.disabled=confirmBox.disabled=false
    }catch(err){
      message.className='failed'
      message.textContent=err.message
      input.value=''
    }finally{input.disabled=false}
  }
}
async function resetWorld(){
  const key=current.key
  const plan=await api('preview-reset',{key})
  form('确认清档',`
    <div class="reset-target">${plan.folders.map(name=>`<div>存档：${esc(key)}/${esc(name)}</div>`).join('')}</div>
    <p>重置以上存档中的所有维度、建筑、玩家背包、经验、成就和模组进度。保留服务端模组、配置、脚本、白名单和管理员。</p>
    <p>旧存档将移至本机 .minedeck/world-backups。${plan.fixedSeed?'当前设置了固定种子，新世界可能生成相同地形。':'当前未指定种子，新世界将使用随机种子。'}</p>
    <label class="row"><input type="checkbox" name="launch" ${plan.eula?'checked':'disabled'}>清档后立即启动，生成新世界</label>
    ${plan.eula?'':'<p>首次启动需单独确认 EULA，清档后请手动启动。</p>'}
    <label class="row failed"><input type="checkbox" required name="confirmed">我已确认清档范围，并已停止所有运行此存档的进程</label>`,
    '确认清档',async data=>{
      const result=await api('reset-world',{key,revision:plan.revision,
        confirmed:data.confirmed==='on',launch:data.launch==='on'})
      const message=result.launched?'已清档，正在启动服务器。请等待日志出现 Done。':
        result.launchError?`已清档，但启动失败：${result.launchError}`:'已清档，下次启动时会生成新世界。'
      $('#worldNote').textContent=`${result.launchError?message:'清档完成。'} 旧存档备份：${result.backup}`
      $('#worldNote').className=result.launchError?'failed':''
      toast(message,!!result.launchError)
      poll().catch(showError)
    },true)
}
function settings(){
  const c=current.config
  form('启动设置',`
    <label>服务端入口<select required name="runtime">${c.entries.map(s=>option(s,s,c.runtime===s)).join('')}</select></label>
    <div class="columns"><label>Java 版本<select name="java">${versions.map(v=>option(v,'Java '+v,v===c.java)).join('')}</select></label>${portField(c.port)}</div>
    <div class="columns">${field('初始内存 (GiB)','minimum',c.minimum,'type="number" min="1" max="256"')}
      ${field('内存上限 (GiB)','maximum',c.maximum,'type="number" min="1" max="256"')}</div>
    <p>每台服务器单独保存。修改端口会同步更新 server.properties。请先关服。</p>`,'保存设置',async data=>{
    await api('configure',data)
    await select(current.key,tab)
    toast('启动设置已保存')
  })
}
function newServer(){
  const sources=items.filter(i=>!i.pack)
  let preview, suggestedName=''
  form('新建服务器',`
    <label>创建方式<select id="source" name="source">
      ${option('zip','从整合包 ZIP 搭建')}
      ${sources.map(i=>option(i.key,'复制 '+i.key)).join('')}
      ${option('','导入可独立启动的服务端 JAR')}</select></label>
    <div id="zipField">
      <label>整合包 ZIP<input type="file" id="packZip" accept=".zip,application/zip"></label>
      <div id="zipMessage" role="status"></div>
      <div id="zipPreview" hidden>
        <label>服务端核心<select id="zipCore"></select></label>
        <details id="modReview">
          <summary id="zipCount"></summary>
          <p>勾选启用。按原包禁用状态、核心来源的禁用名单和常见客户端文件名预选，可手动调整。</p>
          ${search('zipQuery','筛选模组名称')}<div id="zipMods"></div>
        </details>
        <label class="row"><input type="checkbox" id="zipTrust">我信任此整合包，了解模组和脚本可执行代码</label>
      </div>
    </div>
    <div id="jarField"><label>服务端文件<input type="file" name="file" id="serverJar" accept=".jar"></label></div>
    <div class="columns">${field('Minecraft 版本','version','','id="newVersion" placeholder="例如 1.12.2"')}${portField(current?.config?.port===65535?25565:(current?.config?.port||25564)+1)}</div>
    ${field('服务器文件夹名','name','','id="newName" placeholder="例如 Survival-02"')}
    <p id="createHint"></p>`,'创建服务器',async data=>{
    const {file,...details}=data
    let result
    if(data.source==='zip'){
      const core=preview?.cores[$('#zipCore').value]
      if(!core) throw Error('请先选择 ZIP 和匹配的服务端核心。')
      const disabled=Array.from(document.querySelectorAll('#zipMods input:not(:checked)'),el=>el.value)
      submit.textContent='正在创建…'
      for(const el of fields)el.disabled=true
      try{
        result=await api('create-zip',{...details,ticket:preview.ticket,source:core.source,
          runtime:core.runtime,disabled,trusted:$('#zipTrust').checked})
        preview=null
      }finally{
        for(const el of fields)el.disabled=false
        submit.textContent='创建服务器'
      }
    }else result=await api('create',details,data.source?null:file)
    await refresh(result.key,'home')
    toast('服务器已创建')
  })
  const submit=$('#dialogForm footer button:last-child'), version=$('#newVersion')
  const zip=$('#packZip'), message=$('#zipMessage'), coreChoice=$('#zipCore')
  const fields=$('#dialogForm').querySelectorAll('input,select')
  function discard(){
    if(preview)api('discard-zip',{ticket:preview.ticket}).catch(()=>{})
    preview=null
  }
  modal.addEventListener('close',discard,{once:true})
  function count(){
    const total=preview.mods.length, on=$('#zipMods').querySelectorAll('input:checked').length
    $('#zipCount').textContent=`复核模组 · 启用 ${on} / 禁用 ${total-on}`
  }
  coreChoice.onchange=()=>{
    const core=preview.cores[coreChoice.value]
    version.value=preview.version||core.version||''
    version.readOnly=!!version.value
    const off=new Set(core.disabled)
    $('#zipQuery').value=''
    $('#zipMods').innerHTML=preview.mods.map(m=>{
      const reason=m.disabled?'原包禁用':off.has(m.key)?'来源禁用':m.client?'疑似客户端':''
      return `<label><input type="checkbox" value="${esc(m.key)}" ${reason?'':'checked'}>
        <span>${esc(m.name)}</span><small>${reason}</small></label>`
    }).join('')
    count()
  }
  $('#zipMods').onchange=count
  $('#zipQuery').oninput=e=>{
    for(const row of $('#zipMods').children)row.hidden=!row.textContent.toLowerCase().includes(e.target.value.toLowerCase())
  }
  zip.onchange=async()=>{
    discard()
    const file=zip.files[0]
    $('#zipPreview').hidden=true
    $('#zipTrust').checked=$('#zipTrust').required=false
    submit.disabled=true
    version.value=message.textContent=''
    if(!file)return
    message.className=''
    message.textContent=`正在检查 ${size(file.size)} 的整合包…`
    zip.disabled=$('#source').disabled=true
    try{
      preview=await api('preview-zip',{},file)
      if(!modal.open || !zip.isConnected)return discard()
      version.value=preview.version
      const info=[preview.title,preview.version&&'MC '+preview.version,preview.loader].filter(Boolean)
      if(!preview.cores.length)throw Error(`${info.join(' · ')} 未找到匹配的核心。请先安装并停止同版本服务端，或选择自带服务端核心和依赖的 ZIP。`)
      info.push(preview.mods.length+' 个模组')
      message.textContent=info.join(' · ')+(preview.folders.length?'\n导入：'+preview.folders.join('、'):'')
      coreChoice.innerHTML=preview.cores.map((c,i)=>option(i,
        (c.source==='@zip'?'ZIP 自带':c.source)+' · '+c.runtime)).join('')
      $('#zipPreview').hidden=false
      $('#modReview').hidden=!preview.mods.length
      $('#zipTrust').required=true
      coreChoice.onchange()
      const name=$('#newName')
      if(!name.value||name.value===suggestedName){
        suggestedName=(preview.title||file.name.replace(/\.zip$/i,'')).replace(/[<>:"/\\|?*]/g,'-').trim()+'-Server'
        name.value=suggestedName
      }
      submit.disabled=false
    }catch(err){
      discard()
      message.className='failed'
      message.textContent=err.message
      zip.value=''
    }finally{
      zip.disabled=false
      if(zip.isConnected)$('#source').disabled=false
    }
  }
  $('#source').onchange=()=>{
    const key=$('#source').value
    const isZip=key==='zip'
    $('#zipField').hidden=!isZip
    zip.required=isZip
    submit.disabled=isZip&&!preview
    $('#zipTrust').required=isZip&&!!preview
    $('#jarField').hidden=!!key
    $('#serverJar').required=!key
    version.readOnly=!!key
    version.value=isZip?'':key.split('/')[0]||current?.version||'1.12.2'
    if(isZip&&preview) coreChoice.onchange()
    $('#createHint').textContent=isZip?'使用包内核心，或只复用已停服实例的核心与依赖。创建全新世界，不导入存档、账户、光影或 EULA。仅支持已包含模组的离线包。':
      key?'复制核心、依赖、模组、模组配置和脚本。新世界、独立端口，不复制存档、玩家和 server.properties。':
      '仅导入可信的可执行服务端 JAR。需要安装的 Forge 请先安装到「版本号/服务器名」目录，再刷新面板。'
  }
  $('#source').onchange()
}
async function start(agreed=false){
  if(!current.config.eula && !agreed){
    return form('首次启动',`<p>请先阅读 <a href="https://www.minecraft.net/eula" target="_blank" rel="noopener">Minecraft EULA</a>。确认后会在此服务器写入 eula=true。</p>
      <label class="row"><input type="checkbox" required>我已阅读并同意 Minecraft EULA</label>`,'同意并启动',()=>start(true))
  }
  await api('start',{agreed})
  await poll()
  toast('已发起启动，可在日志控制台查看进度')
}
function upload(mod){
  const input=$('#upload')
  input.value=''
  const key=current.key
  input.onchange=async()=>{
    const file=input.files[0]
    if(!file || current.key!==key) return
    if(!confirm(`${mod?'替换 '+mod.name+' 为':'添加'} ${file.name}？\n目标：${current.key}\n模组可以执行代码，仅安装可信文件。`))return
    await task(async()=>{
      await api('upload',{name:file.name,replace:mod?.path},file)
      await select(key,'mods')
      toast(mod?'替换完成，旧版已备份':'模组已添加')
    })
  }
  input.click()
}
function showError(error){
  toast(error.message==='Failed to fetch'?'无法连接本地面板，请检查启动窗口。':error.message,true)
  if(modal.open) $('#body').append($('#toast'))
}
modal.onclose=()=>document.body.append($('#toast'))
modal.oncancel=e=>{if(busy)e.preventDefault()}
async function task(fn){
  if(busy)return
  busy=true
  try{ await fn() }catch(err){showError(err)}finally{busy=false}
}
$('#version').onchange=()=>task(async()=>{
  if(!canLeave())return sidebar()
  await select(items.find(i=>i.version===$('#version').value).key)
})
document.addEventListener('click', e=>{
  const button=e.target.closest('button[data-action]')
  if(!button)return
  const {action,key,path,filter}=button.dataset
  task(async()=>{
    if(['new','settings','quit','select','tab','file','refresh','code','mods','new-file','remove-file'].includes(action) && !canLeave())return
    const index=button.closest('[data-index]')?.dataset.index
    const mod=current?.mods[index]
    switch(action){
      case 'menu':document.body.classList.toggle('open');break
      case 'select':await select(key);break
      case 'tab':if(current)await navigate(button.dataset.tab);break
      case 'refresh':await refresh();toast('已刷新');break
      case 'new':newServer();break
      case 'quit':
        if(confirm('确定退出本地管理面板？')){
          await api('quit')
          document.body.innerHTML=empty('MineDeck 已退出，可以关闭此页面。')
        }
        break
      case 'close':modal.close();break
      case 'start':await start();break
      case 'export-world':await exportWorld();break
      case 'import-world':importWorld();break
      case 'reset-world':await resetWorld();break
      case 'stop':
        if(confirm(`停止 ${current.name} 并保存世界？`)){
          await api('command',{command:'stop'})
          await poll()
          toast('已发送 stop，请等待保存完成')
        }
        break
      case 'settings':settings();break
      case 'copy':await navigator.clipboard.writeText('localhost:'+current.config.port);toast('已复制本机连接地址');break
      case 'mods':case 'code':case 'config':case 'logs':await navigate(action);break
      case 'inspect':await inspect(index);break
      case 'add':upload();break
      case 'replace':upload(mod);break
      case 'toggle':case 'delete':
        if(action==='delete' && !confirm('删除 '+mod.name+'？\n原文件将保留在 .minedeck/backups。'))return
        await api(action==='delete'?'delete':mod.enabled?'disable':'enable',{path:mod.path})
        current=await api('detail')
        drawMods()
        toast(action==='delete'?'已移至备份目录':mod.enabled?'模组已禁用':'模组已启用')
        break
      case 'filter':modFilter=filter;drawMods();break
      case 'file':await openFile(path);break
      case 'new-file':newFile();break
      case 'remove-file':await removeFile();break
      case 'names':toggleNames();break
      case 'save':await save();break
    }
  })
})
task(()=>refresh(localStorage.getItem('mine.active'),'home'))
