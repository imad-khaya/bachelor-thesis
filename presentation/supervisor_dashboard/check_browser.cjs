// Presentation-only UI check; requires the isolated headless browser on port 9223.
const fs = require('node:fs');
const path = require('node:path');
(async () => {
  const targets = await (await fetch('http://127.0.0.1:9223/json')).json();
  const ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl);
  await new Promise(resolve => ws.addEventListener('open', resolve));
  let id = 0; const pending = new Map();
  ws.addEventListener('message', e => { const m = JSON.parse(e.data); if (pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } });
  const send = (method, params = {}) => new Promise((resolve, reject) => { const n = ++id; pending.set(n, m => m.error ? reject(Error(JSON.stringify(m.error))) : resolve(m.result)); ws.send(JSON.stringify({id:n, method, params})); });
  const evaluate = async expression => (await send('Runtime.evaluate', {expression, returnByValue:true, awaitPromise:true})).result.value;
  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', {width:1440,height:1100,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate', {url:'file:///' + path.join(__dirname,'index.html').replaceAll('\\','/')});
  await new Promise(resolve => setTimeout(resolve,1200));
  const checks = await evaluate(`(async()=>{await Promise.all([...document.querySelectorAll('.chart img')].map(i=>i.decode()));return {sections:document.querySelectorAll('main section').length,charts:document.querySelectorAll('.chart img').length,allImagesLoaded:[...document.querySelectorAll('.chart img')].every(i=>i.naturalWidth>0),statisticsRows:document.querySelectorAll('tbody tr').length,noHorizontalOverflow:document.documentElement.scrollWidth<=innerWidth,externalResources:performance.getEntriesByType('resource').filter(r=>/^https?:/.test(r.name)).length}})()`);
  if (checks.sections!==7 || checks.charts!==6 || checks.statisticsRows!==8 || !checks.allImagesLoaded || !checks.noHorizontalOverflow || checks.externalResources) throw Error(JSON.stringify(checks));
  await evaluate(`document.querySelector('.chart').click()`);
  checks.zoomOpens = await evaluate(`document.querySelector('#zoom').open`);
  await evaluate(`document.querySelector('#close').click()`);
  checks.zoomCloses = await evaluate(`!document.querySelector('#zoom').open`);
  if (!checks.zoomOpens || !checks.zoomCloses) throw Error('Zoom check failed');
  for (const [name,section] of [['browser_preview',null],['browser_statistics','s5'],['browser_auc','s6']]) {
    await evaluate(section ? `document.getElementById('${section}').scrollIntoView({behavior:'instant'})` : `scrollTo({top:0,behavior:'instant'})`);
    await new Promise(resolve => setTimeout(resolve,150));
    const shot = await send('Page.captureScreenshot',{format:'png'});
    fs.writeFileSync(path.join(__dirname,name+'.png'),Buffer.from(shot.data,'base64'));
  }
  fs.writeFileSync(path.join(__dirname,'browser_validation.json'),JSON.stringify({status:'PASS',viewport:'1440×1100',...checks},null,2));
  console.log(JSON.stringify(checks));
  await send('Browser.close');
  ws.close();
})().catch(e => { console.error(e); process.exit(1); });
