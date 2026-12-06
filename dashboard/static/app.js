/* All displayed values come from scoped API responses. No fabricated activity. */
(() => {
  if (window.kidSafeLoaded) return;
  window.kidSafeLoaded = true;
  let state = {}, timer, loadSequence = 0, loading = false, eyeBreakTimer = null, eyeBreakLeft = 0;
  const $ = (s) => document.querySelector(s);
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const minutes = (n) => `${Math.floor(Number(n || 0)/60)} phút`;
  const shortTime = (seconds) => { const m=Math.floor(Math.max(0,Number(seconds)||0)/60);return m>=60?`${Math.floor(m/60)}g${m%60?' '+m%60+'p':''}`:`${m}p`; };
  const icons = {
    lock:'<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3M12 14v3"/>',
    unlock:'<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 7.5-2M12 14v3"/>',
    clock:'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    gamepad:'<path d="M7 7h10c3 0 5 10 3 11s-4-3-5-3H9c-1 0-3 4-5 3S4 7 7 7Z"/><path d="M8 9v5m-2.5-2.5h5m5-1h.01m2 2h.01"/>',
    bell:'<path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9m-11 12h4"/>',
    device:'<rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8m-4-4v4"/>',
    study:'<path d="M12 6c-3-2-6-2-9-1v13c3-1 6-1 9 1 3-2 6-2 9-1V5c-3-1-6-1-9 1Zm0 0v13"/>',
    video:'<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m10 9 5 3-5 3Z"/>',
    social:'<path d="M5 4h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H9l-5 4v-4a2 2 0 0 1-1-2V6a2 2 0 0 1 2-2Z"/><path d="M7 9h10m-10 4h6"/>',
    shield:'<path d="M12 3 4 6v6c0 5 4 8 8 10 4-2 8-5 8-10V6Z"/><path d="m9 9 6 6m0-6-6 6"/>',
    settings:'<path d="M4 6h16M4 12h16M4 18h16M8 4v4m8 2v4m-6 2v4"/>',
    folder:'<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z"/>',
    graduate:'<path d="m2 9 10-5 10 5-10 5-10-5Zm4 2v5c3 3 9 3 12 0v-5m4-2v6"/>',
    globe:'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a16 16 0 0 0 0 18 16 16 0 0 0 0-18Z"/>',
    download:'<path d="M12 3v11m-4-4 4 4 4-4M4 15v5h16v-5"/>',
    search:'<circle cx="10.5" cy="10.5" r="5.5"/><path d="m15 15 5 5"/>'
  };
  const icon = (name) => `<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${icons[name]||''}</svg>`;
  const progressLevel = (fraction) => fraction<.5?'green':fraction<.75?'yellow':fraction<=.9?'orange':'red';
  const pendingRequests = () => state.week.pending_requests || state.week.requests.filter(r=>!r.status||r.status==='pending');
  function quotaProgress(used,total) {
    const fraction=total>0?Math.min(1,Math.max(0,used/total)):(used>0?1:0);
    return `<progress max="1" value="${fraction}" data-level="${progressLevel(fraction)}" aria-label="Hạn mức dùng máy đã sử dụng" aria-valuetext="${esc(minutes(used)+' trên '+minutes(total))}"></progress>`;
  }
  function accountMenu(open, focus=false) {
    const menu=$('#account-menu'), toggle=$('[data-action="account-menu"]');
    if(!menu||!toggle)return;
    menu.hidden=!open;toggle.setAttribute('aria-expanded',String(open));
    if(open)menu.querySelector('button:not(:disabled)')?.focus();else if(focus)toggle.focus();
  }
  const mobileNavigation = matchMedia('(max-width: 1100px)');
  const sidebarPreferenceKey = 'ks-sidebar-compact';
  let sidebarCompact = false;
  try { sidebarCompact = localStorage.getItem(sidebarPreferenceKey) === 'true'; } catch {}

  function syncSidebarMode() {
    const toggle = $('.sidebar-toggle');
    if (!toggle) return;
    const compact = sidebarCompact && !mobileNavigation.matches;
    const label = compact ? 'Mở rộng thanh bên' : 'Thu gọn thanh bên';
    document.documentElement.classList.toggle('sidebar-compact', compact);
    toggle.setAttribute('aria-expanded', String(!compact));
    toggle.setAttribute('aria-label', label);
    toggle.title = label;
  }

  function updateSidebarRequests(count = 0) {
    const link = $('#sidebar-requests');
    if (!link) return;
    const badge = link.querySelector('.sidebar-count');
    badge.hidden = count < 1;
    badge.textContent = count > 99 ? '99+' : String(count);
    if (count > 0) link.setAttribute('aria-label', `Yêu cầu từ con, ${count} đang chờ duyệt`);
    else link.removeAttribute('aria-label');
  }

  document.addEventListener('click', event => {
    if (mobileNavigation.matches || !event.target.closest('.sidebar-toggle')) return;
    sidebarCompact = !sidebarCompact;
    syncSidebarMode();
    try { localStorage.setItem(sidebarPreferenceKey, String(sidebarCompact)); } catch {}
  });
  syncSidebarMode();

  let sidebarReturnFocus = null, sidebarLastFocus = null, sidebarInert = [];
  function sidebarControls() {
    return [...($('#navigation')?.querySelectorAll('a[href],button:not(:disabled),input:not(:disabled),select:not(:disabled),textarea:not(:disabled),[tabindex]:not([tabindex="-1"])') || [])]
      .filter(element => element.getClientRects().length && !element.closest('[hidden]'));
  }
  function sidebarOpen(open, restoreFocus=true) {
    const navigation=$('#navigation'), toggle=$('[data-action="menu"]'), backdrop=$('#navigation-backdrop');
    if(!navigation||!toggle)return;
    open=Boolean(open&&mobileNavigation.matches);
    const wasOpen=navigation.classList.contains('open');
    if(open&&!wasOpen) {
      sidebarReturnFocus=document.activeElement;
      sidebarInert=[...document.querySelectorAll('.workspace,.skip')].map(element=>[element,element.inert]);
      sidebarInert.forEach(([element])=>element.inert=true);
    }
    navigation.classList.toggle('open',open);
    toggle.setAttribute('aria-expanded',String(open));
    document.body.classList.toggle('sidebar-open',open);
    if(backdrop)backdrop.hidden=!open;
    if(open) {
      navigation.setAttribute('role','dialog');
      navigation.setAttribute('aria-modal','true');
      (sidebarControls()[0]||navigation).focus();
    } else {
      navigation.removeAttribute('role');
      navigation.removeAttribute('aria-modal');
      sidebarInert.forEach(([element,previous])=>{if(element.isConnected)element.inert=previous;});
      sidebarInert=[];
      accountMenu(false);
      if(wasOpen&&restoreFocus) {
        const previous=sidebarReturnFocus?.isConnected&&sidebarReturnFocus.getClientRects().length?sidebarReturnFocus:toggle;
        previous.focus();
      }
      sidebarReturnFocus=null;
    }
  }
  mobileNavigation.addEventListener('change',()=>{
    syncSidebarMode();
    const active=document.activeElement, navigation=$('#navigation');
    // A tap can open the drawer before the resize notification is dispatched.
    if(mobileNavigation.matches&&navigation?.classList.contains('open'))return;
    // CSS can hide the focused control before the media-query event runs.
    const focused=active===document.body&&sidebarLastFocus?.isConnected?sidebarLastFocus:active;
    const inside=navigation?.contains(focused);
    sidebarLastFocus=null;
    sidebarOpen(false,false);
    if(!inside)return;
    if(mobileNavigation.matches)$('[data-action="menu"]')?.focus();
    else if(!focused.getClientRects().length)
      (navigation.querySelector('nav a[aria-current]')||navigation.querySelector('nav a[href]')||navigation.querySelector('.brand'))?.focus();
  });
  document.addEventListener('pointerdown',event=>{
    if(!$('#navigation')?.contains(event.target))sidebarLastFocus=null;
  },{capture:true});
  document.addEventListener('keydown',event=>{
    const navigation=$('#navigation');
    if(!navigation?.classList.contains('open')||$('#modal')?.open)return;
    if(event.key==='Escape') {
      const account=$('#account-menu');
      if(account&&!account.hidden)return;
      event.preventDefault();sidebarOpen(false);return;
    }
    if(event.key!=='Tab')return;
    const controls=sidebarControls(), first=controls[0], last=controls.at(-1);
    if(!controls.length){event.preventDefault();navigation.focus();return;}
    if(event.shiftKey&&(document.activeElement===first||!navigation.contains(document.activeElement))){event.preventDefault();last.focus();}
    else if(!event.shiftKey&&(document.activeElement===last||!navigation.contains(document.activeElement))){event.preventDefault();first.focus();}
  },{capture:true});
  document.addEventListener('focusin',event=>{
    const navigation=$('#navigation');
    if(navigation?.contains(event.target))sidebarLastFocus=event.target;
    else if(event.target!==document.body)sidebarLastFocus=null;
    if(navigation?.classList.contains('open')&&!$('#modal')?.open&&!navigation.contains(event.target))
      (sidebarControls()[0]||navigation).focus();
  });
  function backgroundRefreshBlocked() {
    const focused=document.activeElement;
    return document.hidden||$('#modal')?.open||$('#navigation')?.classList.contains('open')||
      ($('#screen')?.contains(focused)&&focused.matches('a[href],button,input,select,textarea,[contenteditable="true"],[tabindex]'));
  }
  function scheduleRefresh() {
    clearTimeout(timer);
    const delay=['overview','devices','quick-control','requests'].includes(document.body.dataset.view)?5000:15000;
    timer=setTimeout(()=>{
      if(document.hidden||$('#modal')?.open) scheduleRefresh();
      else if(document.body.dataset.view==='apps') refreshGroupUsage();
      else load({background:true});
    },delay);
  }
  const stamp = (s) => s ? new Date(typeof s === 'number' ? s*1000 : s).toLocaleString('vi-VN') : 'Chưa kết nối';
  const categories = {education:'Giáo dục',entertainment:'Giải trí',social:'Mạng xã hội',games:'Trò chơi',age_inappropriate:'Không phù hợp lứa tuổi (nội dung người lớn)',shopping:'Mua sắm',unclassified:'Chưa phân loại'};
  const titles = {lock:'Khóa ngay',unlock:'Mở khóa tạm thời',normal:'Quay lại bình thường',add_time:'Cộng thêm giờ',reduce_time:'Giảm giờ',reduce_budget:'Đổi phần chia offline',delete_data:'Xóa dữ liệu'};
  function commandTitle(type, seconds=900, target='normal') {
    if(type==='add_time') return 'Cộng '+minutes(seconds)+(target==='entertainment'?' giải trí':'');
    if(type==='reduce_time') return 'Giảm '+minutes(seconds)+({entertainment:' giải trí',games:' chơi trò chơi'}[target]||' dùng máy');
    return titles[type]||type;
  }
  function commandStatus(command) {
    if(command.type==='reduce_time'&&command.ack&&Number.isInteger(command.applied_seconds)){
      const seconds=command.applied_seconds;
      const duration=[Math.floor(seconds/60)?minutes(seconds):'',seconds%60?`${seconds%60} giây`:''].filter(Boolean).join(' ');
      return `<span class="state online">${seconds?'Đã trừ '+duration:'Đã xác nhận · Không trừ giờ'}</span>`;
    }
    const label = command.ack ? 'Máy đã xác nhận' : command.expired ? 'Hết hạn · Chưa có xác nhận' : 'Chờ máy xác nhận';
    return `<span class="state ${command.ack?'online':''}">${label}</span>`;
  }
  function notice(text,error=false) { if($('#notice')) { $('#notice').textContent=text; $('#notice').className=error?'error':''; } }
  async function api(path, method='GET', body, headers={}) {
    const options={method,credentials:'same-origin',headers:{'Content-Type':'application/json',...(method!=='GET'?{'X-CSRF-Token':sessionStorage.getItem('ks-csrf')||''}:{}),...headers},...(body!==undefined?{body:JSON.stringify(body)}:{})};
    let response = await fetch('/api/'+path,options);
    if(response.status===403 && method!=='GET' && path!=='auth/login') {
      const fresh=await fetch('/api/auth/csrf',{credentials:'same-origin'});
      if(fresh.ok){const value=await fresh.json();sessionStorage.setItem('ks-csrf',value.csrf_token);options.headers['X-CSRF-Token']=value.csrf_token;response=await fetch('/api/'+path,options);}
    }
    if(response.status===401 && document.body.dataset.view!=='login'){location.href='/login';throw Error('Phiên đăng nhập đã hết hạn.');}
    let data; try{data=await response.json();}catch{data={detail:'Máy chủ chưa thể xử lý yêu cầu.'};}
    if(!response.ok)throw Error(response.status===403?'Phiên bảo mật cần đăng nhập lại, hoặc bạn không có quyền thực hiện.':response.status===409?(typeof data.detail==='string'?data.detail:'Đang chờ máy trả ngân sách. Hãy đồng bộ trước khi thử lại.'):(typeof data.detail==='string'?data.detail:`Dữ liệu chưa hợp lệ (${response.status}). Kiểm tra các trường đã nhập.`));
    return data;
  }
  const base = () => 'children/'+document.body.dataset.child;
  function writePolicy(scope, changes, endpoint=base()+'/policy') {
    return api(endpoint,'PUT',{...scope.policy,...changes},{'If-Match':'"'+scope.version+'"'});
  }
  const row = (left,right,small='') => `<div class="row"><div class="row-name">${esc(left)}${small?`<small>${esc(small)}</small>`:''}</div><div class="num">${right}</div></div>`;
  const panel = (name,content,extra='')=>`<section class="panel"><div class="panel-heading"><h2>${esc(name)}</h2>${extra}</div>${content}</section>`;
  const empty = (text) => `<p class="empty">${esc(text)}</p>`;
  const list = (items,unit) => items.length?items.map(r=>row(r.subject,esc(unit(r.value)))).join(''):empty('Chưa có hoạt động được đồng bộ.');
  function dayKey() {return new Intl.DateTimeFormat('en-CA',{timeZone:state.policy?.timezone||'Asia/Ho_Chi_Minh',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());}
  function quota() {
    const weekday = new Intl.DateTimeFormat('en-US',{timeZone:state.policy.timezone,weekday:'short'}).format(new Date());
    const dayOff = ['Sat','Sun'].includes(weekday) || (state.policy.holiday_dates || []).includes(dayKey());
    return state.policy[dayOff ? 'weekend_quota_sec' : 'weekday_quota_sec'];
  }
  function online(device) {return device.last_seen && Date.now()/1000-device.last_seen<120;}
  function commandButtons(device) {return `<div class="actions"><button data-command="add_time" data-device="${esc(device.id)}">+ 15 phút</button><button data-command="unlock" data-device="${esc(device.id)}">Mở khóa</button><button data-command="lock" data-device="${esc(device.id)}">Khóa ngay</button></div>`;}
  function deviceRows(controls=true) {return state.devices.length?state.devices.map(d=>`<div class="row"><div class="row-name"><h3>${esc(d.name)}</h3><span class="state ${online(d)?'online':''}">${d.revoked?'Đã thu hồi':online(d)?'Đang kết nối':'Chưa kết nối'}</span><small>Lần cuối: ${esc(stamp(d.last_seen))} · Quy tắc ${d.reported_policy_version===state.version?'đã nhận':'đang chờ nhận'} · Phần giữ: ${minutes(d.allocation.weekday_sec)} ngày thường / ${minutes(d.allocation.weekend_sec)} cuối tuần</small></div>${controls&&!d.revoked?commandButtons(d):''}</div>`).join(''):empty('Chưa có máy của con. Tạo mã ghép đôi để thêm máy.');}
  function chart({guides=false}={}) {
    const lastDay = new Date((state.week.through_date||dayKey())+'T00:00:00Z');
    const days = Array.from({length:7},(_,index)=>{
      const date = new Date(lastDay);
      date.setUTCDate(date.getUTCDate()+index-6);
      const key = date.toISOString().slice(0,10);
      return {key,value:state.week.daily_seconds[key]||0};
    });
    const max = Math.max(60,...days.map(day=>day.value));
    const grid = guides ? '<div class="chart-guides" aria-hidden="true"><i></i><i></i><i></i><i></i></div>' : '';
    return `<div class="bar-chart${guides?' report-chart':''}" role="img" aria-label="Thời gian 7 ngày: ${esc(days.map(day=>day.key+' '+minutes(day.value)).join(', '))}">${grid}${days.map(day=>`<div class="day-bar">
      <span>${shortTime(day.value)}</span>
      <div class="bar-track"><svg class="bar-svg" viewBox="0 0 44 120" preserveAspectRatio="none" aria-hidden="true"><rect class="bar-fill" x="0" y="${120-day.value/max*120}" width="44" height="${day.value/max*120}"/></svg></div>
      <small>${day.key.slice(8)}/${day.key.slice(5,7)}</small></div>`).join('')}</div>`;
  }


  function quickTargetStatus() {
    const select=$('#quick-device'), target=$('#quick-target-status'), normalBtn=$('#quick-normal-btn');
    if(!select||!target)return;
    const device=state.devices.find(d=>d.id===select.value&&!d.revoked);
    select.title=device?.name||'';
    if(!device){target.innerHTML='';if(normalBtn)normalBtn.disabled=true;return;}
    const mode=device.control_mode||'normal';
    const pendingText=device.control_pending?' · Chờ máy xác nhận':'';
    const modeLabel=mode==='lock'?'Đang khóa bởi phụ huynh':mode==='unlock'?'Mở khóa tạm thời (đến hết hôm nay · giữ nguyên quỹ giờ)':'Theo lịch & hạn mức bình thường';
    const modeClass=mode==='lock'?'danger':mode==='unlock'?'online':'';
    target.innerHTML=`<span class="state ${online(device)?'online':''}">${online(device)?'Đang kết nối (Online)':'Chưa kết nối (Offline)'}</span><span class="state ${modeClass}">${modeLabel}${pendingText}</span><span class="caption">Lần cuối: ${esc(stamp(device.last_seen))}</span>`;
    if(normalBtn){
      normalBtn.disabled=false;
      normalBtn.className=mode==='normal'?'soft-button':'primary';
    }
    const reduce=$('#quick-reduce-submit');
    const support=$('#quick-reduction-support');
    if(reduce)reduce.disabled=!device.time_reduction_supported;
    if(support)support.hidden=Boolean(device.time_reduction_supported);
  }
  function quickControlView() {
    const devices=state.devices.filter(d=>!d.revoked), child=esc(document.body.dataset.child);
    const used=state.today.normal_seconds ?? state.today.total_seconds ?? 0;
    const limit=Math.max(0,quota()+(state.today.extra_granted_seconds||0));
    const remaining=Math.max(0,limit-used);
    const extra=state.today.exception_seconds?.[dayKey()]||0;
    const pendingExtra=state.today.pending_extra_seconds||0;
    const pendingReduce=state.today.pending_reduced_seconds||0;
    const pendingEntReduce=state.today.pending_entertainment_reduced_seconds||0;
    const pendingGamesReduce=state.today.pending_games_reduced_seconds||0;
    const gamesGroup=state.policy.app_groups?.games;
    const gamesQuotaAvailable=gamesGroup?.enabled&&['custom','entertainment'].includes(gamesGroup.mode);
    const target=devices.length
      ? `<div class="quick-target"><label for="quick-device">Thiết bị mục tiêu<select id="quick-device" aria-describedby="quick-target-status">${devices.map(d=>`<option value="${esc(d.id)}">${esc(d.name)} · ${online(d)?'Online':'Offline'}</option>`).join('')}</select></label><div id="quick-target-status" class="quick-target-status" aria-live="polite"></div><div class="quick-normal-action"><button type="button" id="quick-normal-btn" class="soft-button" data-quick-command="normal">Quay lại bình thường</button><span class="caption">Hủy Khóa ngay / Mở khóa tạm thời và áp lại lịch + giờ còn lại</span></div></div>`
      : `<div class="pairing-empty"><p>Chưa có thiết bị của con. Tạo mã ghép đôi và kết nối máy trước khi gửi lệnh.</p><select disabled aria-label="Thiết bị mục tiêu"><option>Chọn máy cần điều khiển...</option></select><a class="soft-button" href="/app/devices?child=${child}">Đến trang ghép đôi →</a></div>`;
    const ent = state.today.entertainment_today || {quota_sec:0, remaining_sec:0};
    const quotaBar=`<div class="quick-quota-bar"><div class="quick-quota-head"><div><span class="caption">Thời gian còn lại hôm nay (quỹ giờ bình thường)</span><div class="quick-quota-nums"><strong>Còn ${shortTime(remaining)}</strong><span> / Tổng ${shortTime(limit)}</span></div></div><div class="quick-quota-meta"><span>Đã dùng bình thường: <strong>${shortTime(used)}</strong></span><span>Giải trí còn lại: <strong>${shortTime(ent.remaining_sec)}</strong> / ${shortTime(ent.quota_sec)}</span>${extra?`<span>Giờ ngoại lệ (không trừ quỹ): <strong>${shortTime(extra)}</strong></span>`:''}${pendingExtra?`<span>Đang chờ máy nhận: <strong>+${shortTime(pendingExtra)}</strong></span>`:''}${pendingReduce?`<span>Đang chờ máy giảm: <strong>-${shortTime(pendingReduce)}</strong></span>`:''}${pendingEntReduce?`<span>Đang chờ máy giảm giải trí: <strong>-${shortTime(pendingEntReduce)}</strong></span>`:''}${pendingGamesReduce?`<span>Đang chờ máy giảm giờ chơi: <strong>-${shortTime(pendingGamesReduce)}</strong></span>`:''}</div></div>${quotaProgress(used,limit)}</div>`;
    const presets=[5,10,15,30,60].map(m=>`<button type="button" class="quick-preset${m===15?' active':''}" data-preset-minutes="${m}">${m}p</button>`).join('');
    const addCard=`<section class="panel quick-action-card quick-add-card"><div class="quick-card-icon">${icon('clock')}</div><h2>Cộng hoặc giảm giờ</h2><p>Điều chỉnh quỹ hôm nay. Chọn Trò chơi nếu chỉ muốn giảm giờ chơi trên máy đang chọn.</p><div class="quick-presets" role="group" aria-label="Mức thời gian gợi ý">${presets}</div><div class="quick-add-fields"><label><span>Áp dụng cho quỹ</span><select id="quick-add-target" ${devices.length?'':'disabled'}><option value="normal">Giờ dùng máy (hạn mức chung)</option><option value="entertainment">Quỹ giải trí chung</option><option value="games" ${gamesQuotaAvailable?'':'disabled'}>Riêng nhóm Trò chơi · chỉ giảm</option></select></label><label><span>Số phút (1–1440)</span><input id="quick-add-minutes" type="number" min="1" max="1440" step="1" value="15" inputmode="numeric" ${devices.length?'':'disabled'}></label><label><span>Lý do cho con (tùy chọn)</span><input id="quick-add-reason" type="text" maxlength="200" placeholder="Ví dụ: Thưởng hoặc điều chỉnh giờ hôm nay..." ${devices.length?'':'disabled'}></label></div><div class="quick-time-actions"><button id="quick-add-submit" class="primary add-time" data-quick-command="add_time" ${devices.length?'':'disabled'}>Cộng +15 phút</button><button id="quick-reduce-submit" class="danger" data-quick-command="reduce_time" ${devices.length?'':'disabled'}>Giảm 15 phút</button></div><p id="quick-reduction-support" class="caption" hidden>Máy cần bản KidSafe hỗ trợ giảm giờ và một lần đồng bộ.</p></section>`;
    const basicCards=[['lock','Khóa máy ngay','KidSafe báo cho con trước khi khóa màn hình.','Khóa máy ngay','danger'],['unlock','Mở khóa tạm thời','Cho phép dùng máy đến hết ngày. Nếu đang ở màn hình khóa, con đăng nhập lại vào Windows.','Mở khóa','primary']];
    const cardsHtml=basicCards.map(([symbol,title,description,label,style],i)=>`<section class="panel quick-action-card"><div class="quick-card-icon">${icon(symbol)}</div><h2>${title}</h2><p>${description}</p><button class="${style}" data-quick-command="${['lock','unlock'][i]}" ${devices.length?'':'disabled'}>${label}</button></section>`).join('')+addCard;
    const cmdRows=commandHistory(8);
    const pauseUntil = state.preferences?.pause_until || 0;
    const pauseLeft = Math.max(0, Math.ceil((pauseUntil - Date.now()/1000)/60));
    const pauseCard = `<section class="panel"><div class="panel-heading"><h2>Tạm nghỉ của phụ huynh (2 giờ)</h2></div>${pauseLeft > 0
      ? `<div class="pause-banner"><div><strong>Đang bật chế độ tạm nghỉ</strong><p class="caption">Còn khoảng ${pauseLeft} phút (đã ghi nhật ký trên máy chủ). Lưu ý: bản agent Windows hiện tại vẫn giữ lọc ứng dụng và DNS khi mở khóa.</p></div><button type="button" class="danger" data-action="stop-pause">Kết thúc tạm nghỉ</button></div>`
      : `<div class="actions"><div><p class="caption">Ghi nhận trạng thái tạm nghỉ 2 giờ trên máy chủ và nhật ký kiểm toán. (Agent Windows cần bản hỗ trợ lệnh tạm nghỉ để dừng toàn bộ kiểm soát cục bộ.)</p></div><button type="button" data-action="start-pause">Bật tạm nghỉ 2 giờ</button></div>`}</section>`;
    return `<div class="stack">${panel('Chọn thiết bị & trạng thái hôm nay',target+quotaBar)}<div class="quick-control-grid">${cardsHtml}</div>${pauseCard}<p class="caption quick-explanation">Mở khóa tạm thời không trừ vào quỹ giờ bình thường còn lại (thời gian dùng trong lúc mở khóa được tính riêng là giờ ngoại lệ). Sau khi dùng Khóa máy ngay hoặc Mở khóa tạm thời, bấm «Quay lại bình thường» để đưa máy về lại lịch và quỹ giờ hôm nay. Quy tắc chặn ứng dụng và website vẫn áp dụng.</p>${panel('Trạng thái lệnh gần đây',cmdRows)}</div>`;
  }
  function toolsSummary() {
    const stats=state.policyStats, child=esc(document.body.dataset.child);
    return `<div class="summary-stats">${row('Ứng dụng đang kiểm soát',String(stats.controlled_app_count))}${row('Tên miền đang chặn',String(stats.blocked_domain_count))}</div><div class="tools-links"><a class="soft-button" href="/app/time?child=${child}">Điều chỉnh lịch của con →</a><a class="soft-button" href="/app/quick-control?child=${child}">Điều khiển nhanh →</a></div>`;
  }
  function entertainmentProgress(data, approximate) {
    const fraction=data.quota_sec>0?Math.min(1,data.remaining_sec/data.quota_sec):0;
    const spent=data.quota_sec>0?data.used_sec/data.quota_sec:1;
    return `<progress max="1" value="${fraction}" data-level="${progressLevel(spent)}" aria-label="Thời gian giải trí còn lại" aria-valuetext="${approximate?'Tạm tính ':''}${esc(minutes(data.remaining_sec)+' trên '+minutes(data.quota_sec))}"></progress>`;
  }
  function overview() {
    const used=state.today.normal_seconds ?? state.today.total_seconds;
    const limit=Math.max(0,quota()+(state.today.extra_granted_seconds||0));
    const pendingReq=state.week.pending_request_count ?? pendingRequests().length;
    const submittedTasks=state.week.submitted_task_count || 0;
    const pending=pendingReq + submittedTasks;
    const devices=state.devices.filter(d=>!d.revoked);
    const child=esc(document.body.dataset.child);
    const extra=state.today.exception_seconds?.[dayKey()]||0;
    const entertainment=state.today.entertainment_today;
    const missingReports=entertainment.devices_count-entertainment.reporting_devices;
    const awaitingReports=missingReports>0&&entertainment.reporting_devices===0;
    const pauseUntil = state.preferences?.pause_until || 0;
    const pauseLeft = Math.max(0, Math.ceil((pauseUntil - Date.now()/1000)/60));
    const pauseBanner = pauseLeft > 0 ? `<div class="pause-banner"><div><strong>Đang trong chế độ tạm nghỉ của phụ huynh (còn ~${pauseLeft} phút)</strong><p class="caption">Đã ghi nhận trên máy chủ &amp; nhật ký kiểm toán.</p></div><a class="soft-button" href="/app/quick-control?child=${child}">Quản lý tạm nghỉ →</a></div>` : '';
    return `${pauseBanner?`<div class="stack">${pauseBanner}</div>`:''}<div class="metrics">
      <section class="metric"><div class="metric-title"><div class="metric-icon">${icon('clock')}</div><h2>Thời gian dùng máy hôm nay</h2></div><div class="metric-value"><strong>${shortTime(used)}</strong><span>/ ${shortTime(limit)}</span></div>${extra?`<p class="metric-note">Giờ ngoại lệ: ${shortTime(extra)}, ghi riêng.</p>`:''}${state.today.pending_extra_seconds?`<p class="metric-note">+${shortTime(state.today.pending_extra_seconds)} đang chờ máy nhận.</p>`:''}<div class="metric-bottom">${quotaProgress(used,limit)}</div></section>
      <section class="metric"><div class="metric-title"><div class="metric-icon">${icon('gamepad')}</div><h2>Giải trí còn lại hôm nay</h2></div><div class="metric-value"><strong>${awaitingReports?'—':Math.floor(entertainment.remaining_sec/60)+'p'}</strong><span>/ ${Math.floor(entertainment.quota_sec/60)}p</span></div>${missingReports>0?`<p class="metric-note">${awaitingReports?'':'Tạm tính. '}Chờ dữ liệu từ ${missingReports}/${entertainment.devices_count} máy.</p>`:''}<div class="metric-bottom">${awaitingReports?'':entertainmentProgress(entertainment,missingReports>0)}</div></section>
      <section class="metric"><div class="metric-title"><div class="metric-icon">${icon('bell')}</div><h2>Yêu cầu đang chờ duyệt</h2></div><div class="metric-value"><strong>${pending}</strong></div>${submittedTasks?`<p class="metric-note">Gồm ${submittedTasks} nhiệm vụ con báo xong.</p>`:''}<div class="metric-bottom"><a class="soft-button" href="/app/requests?child=${child}">Xem yêu cầu →</a></div></section>
    </div><div class="two-col"><div class="stack">${panel('Một tuần sử dụng',chart({guides:true})+(Object.values(state.week.daily_seconds).some(value=>value>0)?'':'<p class="chart-empty">Chưa có thời gian sử dụng được đồng bộ trong 7 ngày này.</p>'))}${panel('Thiết bị của con',deviceRows(false))}</div><div class="stack">${panel('Công cụ & Kiểm soát',toolsSummary())}${panel('Hoạt động được ghi nhận',`<div class="summary-stats">${row('Lượt bị chặn tuần này',String(state.week.blocked_count))}${row('Xin thêm giờ',String(state.week.request_count ?? state.week.requests.length))}${row('Thiết bị đang kết nối',`${devices.filter(online).length} / ${devices.length}`)}</div>`)}${panel('Ứng dụng dùng nhiều',list(state.week.top_apps.slice(0,4),minutes))}</div></div>`;
  }
  const scheduleDays = ['Thứ hai','Thứ ba','Thứ tư','Thứ năm','Thứ sáu','Thứ bảy','Chủ nhật'];
  const shortDays = ['T2','T3','T4','T5','T6','T7','CN'];
  const quotaNames = {weekday:'weekday_quota_sec',weekend:'weekend_quota_sec',entertainment:'entertainment_quota_sec'};
  const quotaError = 'Thời gian giải trí không được vượt quá tổng hạn mức dùng máy trong ngày';
  const slotTime = slot => String(Math.floor(slot/2)).padStart(2,'0') + (slot%2 ? ':30' : ':00');
  const dayMinutes = slots => slots.filter(Boolean).length * 30;
  const dayTotal = value => value === 1440 ? '24g' : `${Math.floor(value/60)}g ${String(value%60).padStart(2,'0')}p`;

  function timeView() {
    state.scheduleDraft = state.policy.schedule.map(slots => [...slots]);
    const quotaForm = `<form id="quota-form"><div class="form-grid quota-grid">
      ${[['weekday','Ngày thường · phút'],['weekend','Cuối tuần · phút'],['entertainment','Giải trí mỗi ngày · phút']].map(([name,label]) => `<label><span>${label}</span><input name="${name}" type="number" min="0" max="1440" step="any" required value="${state.policy[quotaNames[name]]/60}" ${name==='entertainment'?'aria-describedby="quota-error"':''}></label>`).join('')}
    </div><p class="quota-note">Lưu ý: Hạn mức sử dụng trong ngày (Ngày thường / Cuối tuần) đã bao gồm cả thời gian Giải trí mỗi ngày ở trong đó. Khi dùng hết quỹ giải trí, các nhóm ứng dụng Trò chơi và Xem video sẽ tự động khóa, nhưng con vẫn có thể dùng máy cho mục đích Học tập trong thời gian còn lại.</p><p id="quota-error" class="quota-error" role="alert" hidden></p><div class="actions"><button class="primary">Lưu hạn mức</button></div></form>`;
    const holidays = (state.policy.holiday_dates || []).map(day => holidayField(day)).join('');
    const holidayForm = `<form id="holiday-form"><p>Ngày ba mẹ chọn sẽ dùng hạn mức cuối tuần. Lịch mở máy vẫn theo thứ trong tuần.</p>
      <div id="holiday-fields">${holidays || holidayField('')}</div>
      <div class="actions"><button type="button" data-add-holiday>Thêm ngày</button><button class="primary" type="submit">Lưu ngày lễ</button></div></form>`;
    const weekActions = `<div class="actions schedule-actions"><button data-action="schedule-all">Cho phép cả tuần</button><button data-action="schedule-none">Tắt cả tuần</button></div>`;
    const timeOptions = (start, end, selected) => Array.from({length:end-start+1},(_,index)=>{
      const slot = start+index;
      return `<option value="${slot}" ${slot===selected?'selected':''}>${slotTime(slot)}</option>`;
    }).join('');
    const rangeForm = `<form id="schedule-range-form" class="schedule-range">
      <h3>Chỉnh nhiều khung giờ</h3>
      <fieldset><legend>Chọn ngày</legend><div class="schedule-range-days">
        ${scheduleDays.map((day,index)=>`<label class="check"><input type="checkbox" name="day" value="${index}">${day}</label>`).join('')}
      </div></fieldset>
      <div class="form-grid"><label>Từ giờ<select name="start">${timeOptions(0,47,16)}</select></label>
        <label>Đến giờ<select name="end">${timeOptions(1,48,36)}</select></label></div>
      <p id="schedule-range-message" role="status"></p>
      <div class="actions"><button type="submit" value="allow">Cho phép khung giờ</button><button type="submit" value="block">Khóa khung giờ</button></div>
    </form>`;
    const hourLabels = [0,12,24,36,48].map(slot => `<span class="schedule-hour${slot===48?' schedule-end':''}" data-mark="${slot}">${slotTime(slot)}</span>`).join('');
    const rows = state.scheduleDraft.map((slots,day) => `<div class="schedule-line schedule-day"><span class="schedule-day-label">${shortDays[day]}</span>${slots.map((on,slot) => {
      const range = slotTime(slot)+' - '+slotTime(slot+1);
      return `<button type="button" data-day="${day}" data-slot="${slot}" tabindex="${day===0&&slot===0?0:-1}" aria-pressed="${on}" title="${range}" aria-label="${scheduleDays[day]}, ${range}"></button>`;
    }).join('')}<span class="schedule-total" data-total-day="${day}">${dayTotal(dayMinutes(slots))}</span></div>`).join('');
    const schedule = `${rangeForm}<p class="schedule-note" id="schedule-help">Mỗi ô là 30 phút. Dùng phím mũi tên để di chuyển và phím cách để đổi một ô. Lưu lịch sau khi chỉnh.</p>
      <div class="schedule-scroll" role="region" aria-label="Lịch sử dụng trong tuần" aria-describedby="schedule-help"><div id="schedule" class="schedule-grid"><div class="schedule-line schedule-hours">${hourLabels}</div>${rows}</div></div>
      <div class="schedule-legend"><span><i class="swatch" aria-hidden="true"></i>Được phép sử dụng</span><span><i class="swatch swatch-locked" aria-hidden="true"></i>Khung giờ khóa máy</span></div>
      <div id="schedule-warning" class="schedule-warning" role="status" hidden></div>
      <button class="primary" data-action="save-schedule">Lưu lịch sử dụng</button>`;
    const eyeEnabled = Boolean(state.preferences?.eye_break_enabled);
    const eyeBreakPanel = panel('Nhắc nghỉ mắt 20-20-20 (học sinh tiểu học)',
      `<div class="row"><div class="row-name"><h3>Gợi ý nghỉ mắt định kỳ</h3><small>Khi bật, màn hình của con hiển thị hướng dẫn quy tắc 20-20-20 (mỗi 20 phút nhìn xa 6 mét trong 20 giây) và đồng hồ đếm 20 giây.</small></div><button class="group-toggle" type="button" role="switch" data-action="toggle-eye-break" aria-label="Bật nhắc nghỉ mắt 20-20-20" aria-checked="${eyeEnabled}"><span class="group-switch" aria-hidden="true"></span><span data-toggle-label>${eyeEnabled?'Bật':'Tắt'}</span></button></div>`);
    return `<div class="stack time-settings">${panel('Hạn mức dùng chung',quotaForm)}${eyeBreakPanel}${panel('Ngày lễ của con',holidayForm)}${panel('Lịch sử dụng trong tuần',schedule,weekActions)}</div>`;
  }

  function holidayField(day) {
    return `<div class="actions"><label>Ngày lễ<input type="date" name="holiday" value="${esc(day)}"></label>
      <button type="button" data-remove-holiday>Bỏ ngày</button></div>`;
  }

  function applyScheduleRange(form, allowed) {
    const data = new FormData(form);
    const days = data.getAll('day').map(Number);
    const start = Number(data.get('start')), end = Number(data.get('end'));
    const feedback = $('#schedule-range-message');
    const error = !days.length ? 'Chọn ít nhất một ngày.' : end<=start ? 'Chọn giờ kết thúc sau giờ bắt đầu.' : '';
    feedback.classList.toggle('error',Boolean(error));
    if (error) {
      feedback.textContent = error;
      (days.length ? form.elements.end : form.querySelector('[name="day"]')).focus();
      return;
    }
    days.forEach(day=>state.scheduleDraft[day].fill(allowed,start,end));
    $('#schedule').querySelectorAll('button[data-day]').forEach(button=>{
      button.setAttribute('aria-pressed',String(state.scheduleDraft[button.dataset.day][button.dataset.slot]));
    });
    validateTimeSettings();
    feedback.textContent = `Đã ${allowed?'cho phép':'khóa'} ${slotTime(start)}–${slotTime(end)} cho ${days.length} ngày trong bản chỉnh sửa. Bấm Lưu lịch sử dụng để áp dụng.`;
  }

  document.addEventListener('focusin',event=>{
    if (!event.target.matches('#schedule button[data-day]')) return;
    $('#schedule button[tabindex="0"]')?.setAttribute('tabindex','-1');
    event.target.tabIndex = 0;
  });
  document.addEventListener('keydown',event=>{
    const slot = event.target.closest('#schedule button[data-day]');
    const offsets = {ArrowLeft:[0,-1], ArrowRight:[0,1], ArrowUp:[-1,0], ArrowDown:[1,0]};
    if (!slot || !Object.hasOwn(offsets,event.key)) return;
    event.preventDefault();
    const [dayOffset,slotOffset] = offsets[event.key];
    const day = Number(slot.dataset.day)+dayOffset, index = Number(slot.dataset.slot)+slotOffset;
    $(`#schedule [data-day="${day}"][data-slot="${index}"]`)?.focus();
  });

  document.addEventListener('click', event => {
    if (event.target.closest('[data-add-holiday]')) {
      $('#holiday-fields').insertAdjacentHTML('beforeend',holidayField(''));
      $('#holiday-fields').lastElementChild.querySelector('input').focus();
    } else if (event.target.closest('[data-remove-holiday]')) {
      event.target.closest('.actions').remove();
      $('[data-add-holiday]').focus();
    }
  });

  function quotaDraft(form) {
    return Object.fromEntries(Object.entries(quotaNames).map(([name,key]) => [key,Math.round(form.elements[name].valueAsNumber*60)]));
  }

  function validateTimeSettings() {
    const form = $('#quota-form');
    if (!form) return false;
    const draft = quotaDraft(form);
    const excessive = draft.entertainment_quota_sec > Math.min(draft.weekday_quota_sec,draft.weekend_quota_sec);
    const input = form.elements.entertainment;
    input.setCustomValidity(excessive ? quotaError : '');
    input.setAttribute('aria-invalid',String(excessive));
    const error = $('#quota-error');
    error.hidden = !excessive;
    error.textContent = excessive ? quotaError : '';
    const valid = form.matches(':valid');
    form.querySelector('button').disabled = !valid || form.dataset.saving === 'true';

    const warnings = new Map();
    state.scheduleDraft.forEach((slots,day) => {
      const total = dayMinutes(slots);
      $(`[data-total-day="${day}"]`).textContent = dayTotal(total);
      const input = form.elements[day<5 ? 'weekday' : 'weekend'];
      const limit = Math.round(input.valueAsNumber*60);
      if (input.validity.valid && total>0 && total*60<limit) {
        if (!warnings.has(limit)) warnings.set(limit,[]);
        warnings.get(limit).push(scheduleDays[day]);
      }
    });
    const warning = $('#schedule-warning');
    const format = new Intl.NumberFormat('vi-VN',{maximumFractionDigits:2});
    const content = [...warnings].map(([limit,days]) => `<p><strong>Lưu ý:</strong> Tổng khung giờ mở máy của ${days.join(', ')} đang ít hơn Hạn mức ngày (${format.format(limit/60)} phút). Trong những ngày này, máy của con sẽ khóa sớm ngay khi hết khung giờ xanh.</p>`).join('');
    if (warning.innerHTML !== content) warning.innerHTML = content;
    warning.hidden = !content;
    return valid;
  }

  let timeSave = Promise.resolve();
  function saveTimeSettings(changes) {
    const scope = state;
    const endpoint = base()+'/policy';
    const save = timeSave.then(async () => {
      const result = await writePolicy(scope,changes,endpoint);
      Object.assign(scope.policy,changes);
      scope.version = result.version;
      if (state === scope && $('#quota-form')) notice('Đã lưu quy tắc. Đang chờ máy của con nhận và áp dụng.');
    });
    timeSave = save.catch(()=>{});
    return save;
  }

  const groupLabels = {
    study:['Học tập','study'],
    games:['Trò chơi','gamepad'],
    video:['Xem video & Giải trí','video'],
    social:['Mạng xã hội & Trình duyệt','social'],
    blocked:['Ứng dụng chặn tuyệt đối','shield']
  };
  const groupModes = {
    daily:'Chỉ dùng hạn mức ngày',
    entertainment:'Trừ quỹ giải trí',
    custom:'Hạn mức riêng của nhóm'
  };
  const clockLabel = value => String(Math.floor(value/60)).padStart(2,'0')+':'+String(value%60).padStart(2,'0');
  const clockMinute = value => /^\d{2}:\d{2}$/.test(value) ? Number(value.slice(0,2))*60+Number(value.slice(3)) : NaN;

  function groupBadges(key, group) {
    if (key==='blocked') return '<span class="group-badge group-badge-danger">Luôn khóa</span>';
    const mode = group.mode==='custom' ? minutes(group.quota_sec)+' mỗi ngày cho nhóm' :
      group.mode==='entertainment' ? 'Trừ quỹ giải trí • Tự khóa khi hết giờ' : 'Không trừ quỹ giải trí';
    const window = group.window;
    const hours = window ? [window.days.length===7?'':window.days.map(day=>shortDays[day]).join(', '),
      clockLabel(window.start_minute)+' – '+clockLabel(window.end_minute)].filter(Boolean).join(' • ') : 'Theo lịch chung';
    const exhausted = group.enabled && group.mode==='entertainment' && state.today.entertainment_today?.remaining_sec===0;
    const reportedGroups = state.today.app_group_today_seconds;
    const hasGroupUsed = reportedGroups && Object.prototype.hasOwnProperty.call(reportedGroups, key);
    const groupUsedSec = hasGroupUsed ? reportedGroups[key] : null;
    const groupExhausted = group.enabled && group.mode==='custom' && (groupUsedSec || 0)>=group.quota_sec;
    const usedBadge = group.mode==='custom'
      ? `<span class="group-badge">${groupUsedSec === null ? 'Đã dùng hôm nay: Chưa có dữ liệu' : `Đã dùng: ${minutes(groupUsedSec)} / ${minutes(group.quota_sec)}`}</span>`
      : group.mode==='entertainment' && groupUsedSec !== null
      ? `<span class="group-badge">Đã dùng hôm nay: ${minutes(groupUsedSec)}</span>`
      : '';
    const locked = !group.enabled ? 'Đã khóa nhóm' : exhausted ? 'Đã khóa do hết giờ giải trí' :
      groupExhausted ? 'Đã khóa do hết giờ của nhóm' : '';
    return `<span class="group-badge">${mode}</span><span class="group-badge">${hours}</span>${usedBadge}${locked?`<span class="group-badge group-badge-danger">${locked}</span>`:''}`;
  }

  function groupPreview(key, group) {
    const legacy = key==='games' ? state.policy.entertainment_apps : [];
    const names = [...new Set([...group.apps.map(app=>app.name),...legacy])];
    const identity = legacy.length ? 'Có ứng dụng cũ chỉ nhận diện theo tên' : 'Nhận diện SHA-256 ✓';
    const preview = names.length ? names.slice(0,3).join(', ')+(names.length>3?` +${names.length-3}`:'') : 'Chưa thêm ứng dụng';
    return `<p>${names.length} ứng dụng • ${identity}</p><p class="group-preview" title="${esc(preview)}">${esc(preview)}</p>`;
  }

  function groupMembers(group, legacy) {
    const entries = [...group.apps, ...legacy.map(name=>({name}))];
    if (!entries.length) return '<p class="muted">Chưa có ứng dụng trong nhóm.</p>';
    return entries.map((app,index)=>`<div class="group-member"><strong>${esc(app.name)}</strong>
      <code class="group-badge" title="${esc(app.sha256||'')}" >${app.sha256?'SHA-256 '+esc(app.sha256.slice(0,12))+'…':'Chỉ tên tệp'}</code>
      <button type="button" class="group-remove" data-remove-app="${index}" aria-label="Xóa ${esc(app.name)}">×</button></div>`).join('');
  }

  function observedPickerMarkup(observed) {
    return observed.length
      ? `<label class="group-observed-picker">Chọn ứng dụng từ máy của con<select name="observed_app"><option value="">Chọn ứng dụng (${observed.length})</option>${observed.map(app => `<option value="${esc(observedAppKey(app))}">${esc(app.name)} (${esc(app.sha256.slice(0, 10))}…${app.devices?.length ? ' · ' + esc(app.devices.join(', ')) : ''})</option>`).join('')}</select></label>`
      : '<p class="muted">Mở ứng dụng cần quản lý trên máy Windows đã ghép đôi. Danh sách sẽ hiện tên tệp và mã SHA-256 sau khi máy đồng bộ.</p>';
  }

  function observedAppKey(app) { return app.name.toLowerCase()+':'+app.sha256; }

  function groupEditor(key, group) {
    const window = group.window;
    const legacy = key==='games' ? state.policy.entertainment_apps : [];
    const restrictions = key==='blocked' ? '<p class="muted">Nhóm này luôn khóa, kể cả trong giờ sử dụng được phép.</p>' : `
      <div class="group-editor-grid">
        <fieldset><legend>A. Cách tính thời gian</legend>
          <label>Chế độ<select name="mode">${Object.entries(groupModes).map(([mode,label])=>`<option value="${mode}" ${group.mode===mode?'selected':''}>${label}</option>`).join('')}</select></label>
          <p class="muted" data-entertainment-help ${group.mode==='entertainment'?'':'hidden'}>Nhóm tự khóa khi hết quỹ giải trí trong ngày.</p>
          <label data-custom-limit ${group.mode==='custom'?'':'hidden'}>Hạn mức riêng · phút<input type="number" name="quota" min="0" max="1440" step="any" value="${(group.quota_sec??1800)/60}" ${group.mode==='custom'?'':'disabled'}></label>
        </fieldset>
        <fieldset><legend>B. Ngày và khung giờ</legend>
          <label>Lịch sử dụng<select name="window"><option value="shared">Dùng theo lịch tuần chung</option><option value="own" ${window?'selected':''}>Khung giờ riêng</option></select></label>
          <div class="group-window" ${window?'':'hidden'}>
            <div class="group-days" role="group" aria-label="Ngày được phép">${shortDays.map((day,i)=>`<label class="check"><input name="day" value="${i}" type="checkbox" ${!window||window.days.includes(i)?'checked':''}>${day}</label>`).join('')}</div>
            <div class="form-grid"><label>Bắt đầu<input name="start" type="time" value="${clockLabel(window?.start_minute??1080)}"></label><label>Kết thúc<input name="end" type="time" value="${clockLabel(window?.end_minute===1440?0:window?.end_minute??1260)}"></label></div>
            <p class="muted">Khung giờ riêng áp dụng trong lịch chung. Chọn kết thúc 00:00 để dùng đến hết ngày.</p>
          </div>
        </fieldset>
      </div>`;
    const observed = state.observedApps || [];
    const observedPicker = `<div class="group-observed-slot">${observedPickerMarkup(observed)}</div>`;
    return `<form class="group-editor" id="group-form-${key}" data-group-form="${key}" hidden>${restrictions}
      <fieldset><legend>C. Ứng dụng và mã SHA-256</legend>
        <div class="group-members">${groupMembers(group,legacy)}</div>
        ${observedPicker}
        <div class="group-app-inputs"><label>Tên tệp .exe<input name="app_name" maxlength="100" placeholder="Ví dụ: game.exe" autocomplete="off"></label>
          <label>Mã SHA-256<input name="app_hash" maxlength="64" spellcheck="false" autocomplete="off" placeholder="64 ký tự hex"></label></div>
        <input name="exe_file" type="file" accept=".exe" hidden>
        <div class="actions group-app-actions"><button type="button" data-group-action="choose">${icon('folder')} Chọn tệp .exe trên máy này</button>
          <button type="button" data-group-action="add">+ Thêm vào nhóm</button></div>
        <p class="muted">Mã băm được tính trong trình duyệt. Tệp ở lại trên máy này.</p>
        ${['social','video'].includes(key)?'<p class="muted">Nếu thêm trình duyệt, cả thời gian dùng trình duyệt sẽ thuộc nhóm này. Quy tắc từng tên miền nằm ở Lọc website.</p>':''}
      </fieldset>
      <fieldset><legend>D. Lời nhắn cho con khi ứng dụng bị khóa</legend>
        <label>Lời nhắn<textarea name="message" maxlength="280" rows="2" placeholder="Ví dụ: Con vẫn có thể dùng ứng dụng học tập nhé.">${esc(group.message)}</textarea></label>
      </fieldset>
      <p class="group-form-status" role="status" hidden></p><button type="submit" class="primary">Lưu cấu hình nhóm</button>
    </form>`;
  }

  function appView() {
    state.groupDrafts = {};
    const groups = Object.entries(groupLabels).map(([key,[name,symbol]])=>{
      const group = state.policy.app_groups[key];
      return `<section class="panel app-group" data-app-group="${key}">
        <div class="group-row">
          <div class="group-identity"><div class="group-icon">${icon(symbol)}</div><div>
            <h2>${name}</h2><div class="group-meta">${groupPreview(key,group)}</div>
          </div></div>
          <div class="group-badges">${groupBadges(key,group)}</div>
          <div class="group-actions">
            <button class="group-config" type="button" data-group-action="config" aria-expanded="false" aria-controls="group-form-${key}">${icon('settings')} Cấu hình</button>
            <button class="group-toggle" type="button" data-group-action="toggle" role="switch" aria-label="Cho phép nhóm ${name}" aria-checked="${group.enabled}" ${key==='blocked'?'disabled':''}>
              <span class="group-switch" aria-hidden="true"></span><span data-toggle-label>${group.enabled?'Bật':'Tắt'}</span>
            </button>
          </div>
        </div>${groupEditor(key,group)}
      </section>`;
    }).join('');
    const legacy = `<details class="panel legacy-app-rules"><summary>Quy tắc ứng dụng nâng cao</summary>
      <form id="apps-form"><p>Quy tắc ở đây áp dụng cùng với năm nhóm phía trên.</p>
        <label>Chế độ<select name="mode"><option value="blocklist" ${state.policy.app_mode==='blocklist'?'selected':''}>Chặn theo danh sách</option><option value="allowlist" ${state.policy.app_mode==='allowlist'?'selected':''}>Chỉ cho phép theo danh sách</option></select></label>
        <label>Danh sách · mỗi dòng: ten.exe, SHA256<textarea name="rules" spellcheck="false" rows="4">${esc(state.policy.apps.map(a=>a.name+', '+a.sha256).join('\n'))}</textarea></label>
        <div class="actions"><button class="primary">Lưu quy tắc ứng dụng</button></div>
      </form></details>`;
    return `<div class="stack app-groups">${groups}${legacy}</div>`;
  }

  function syncSwitch(toggle, enabled) {
    toggle.setAttribute('aria-checked',String(enabled));
    toggle.querySelector('[data-toggle-label]').textContent = enabled?'Bật':'Tắt';
  }

  function refreshGroupRow(card) {
    const key = card.dataset.appGroup;
    const group = state.policy.app_groups[key];
    card.querySelector('.group-badges').innerHTML = groupBadges(key,group);
    card.querySelector('.group-meta').innerHTML = groupPreview(key,group);
    syncSwitch(card.querySelector('.group-toggle'),group.enabled);
  }

  async function refreshGroupUsage() {
    const scope = state;
    try {
      const [report, observed] = await Promise.all([api(base()+'/reports?days=1'), api(base()+'/apps/observed')]);
      if (scope===state && document.body.dataset.view==='apps') {
        state.today = report;
        if (Array.isArray(observed)) {
          const revision = JSON.stringify(observed);
          state.observedApps = observed;
          document.querySelectorAll('.group-editor').forEach(form => {
            const slot = form.querySelector('.group-observed-slot');
            if (!slot || slot.observedRevision===revision || slot.contains(document.activeElement)) return;
            const prev = form.elements.observed_app?.value ?? '';
            slot.innerHTML = observedPickerMarkup(observed);
            slot.observedRevision = revision;
            if (form.elements.observed_app && observed.some(app=>observedAppKey(app)===prev)) form.elements.observed_app.value = prev;
          });
        }
        document.querySelectorAll('[data-app-group]').forEach(refreshGroupRow);
        if ($('#freshness')) $('#freshness').textContent = 'Cập nhật '+new Date().toLocaleTimeString('vi-VN');
      }
    } catch {
      // Retain the last report until the next refresh.
    } finally {
      if (scope===state && document.body.dataset.view==='apps') scheduleRefresh();
    }
  }

  function groupStatus(form, message, error=false) {
    const status = form.querySelector('.group-form-status');
    status.textContent = message;
    status.hidden = !message;
    status.classList.toggle('error',error);
  }

  function groupDraft(key) {
    return state.groupDrafts[key] ??= {
      apps: state.policy.app_groups[key].apps.map(app=>({...app})),
      legacy: key==='games' ? [...state.policy.entertainment_apps] : []
    };
  }

  function addGroupApp(form, draft) {
    const name = form.elements.app_name.value.trim();
    const sha256 = form.elements.app_hash.value.trim().toLowerCase();
    if (!/^[\p{L}\p{M}\p{N}_. ()\[\]-]+\.exe$/iu.test(name)||!/^[\da-f]{64}$/.test(sha256)) {
      throw Error('Nhập tên .exe và mã SHA-256 gồm 64 ký tự hex.');
    }
    if (draft.apps.some(app=>app.name.toLowerCase()===name.toLowerCase()||app.sha256.toLowerCase()===sha256)) {
      throw Error('Tên tệp hoặc mã SHA-256 đã có trong nhóm.');
    }
    draft.apps.push({name,sha256});
    draft.legacy = draft.legacy.filter(app=>app.toLowerCase()!==name.toLowerCase());
    form.elements.app_name.value = form.elements.app_hash.value = '';
    if (form.elements.observed_app) form.elements.observed_app.value = '';
    form.querySelector('.group-members').innerHTML = groupMembers(draft,draft.legacy);
    groupStatus(form,'Đã thêm vào bản nháp. Bấm Lưu cấu hình nhóm để áp dụng.');
  }

  async function hashGroupApp(input) {
    const file = input.files[0], form = input.form;
    if (!file) return;
    const add = form.querySelector('[data-group-action="add"]');
    add.disabled = true;
    try {
      if (!/\.exe$/i.test(file.name)||file.name.length>100) throw Error('Chọn tệp .exe có tên tối đa 100 ký tự.');
      if (!globalThis.crypto?.subtle) throw Error('Cần mở trang HTTPS tin cậy để tính mã băm. Bạn có thể nhập mã thủ công.');
      if (file.size>256*1024*1024) throw Error('Tệp lớn hơn 256 MB. Hãy nhập mã SHA-256 thủ công.');
      groupStatus(form,'Đang tính SHA-256…');
      const digest = await crypto.subtle.digest('SHA-256',await file.arrayBuffer());
      if (input.files[0]!==file||!form.isConnected) return;
      form.elements.app_name.value = file.name;
      form.elements.app_hash.value = [...new Uint8Array(digest)].map(byte=>byte.toString(16).padStart(2,'0')).join('');
      groupStatus(form,'Đã tính mã băm. Bấm Thêm vào nhóm để tiếp tục.');
    } catch (error) {
      if(input.files[0]===file) groupStatus(form,error.message,true);
    } finally {
      if (input.files[0]===file) {
        input.value = '';
        add.disabled = false;
      }
    }
  }

  function readGroupSettings(form, key) {
    const fields = form.elements;
    if (fields.app_name.value.trim() || fields.app_hash.value.trim()) {
      form.querySelector('[data-group-action="add"]').focus();
      throw Error('Bấm Thêm vào nhóm cho ứng dụng đang nhập, rồi lưu cấu hình.');
    }
    const draft = groupDraft(key);
    const current = state.policy.app_groups[key];
    const updated = {...current, apps:[...draft.apps], message:fields.message.value.trim()};
    if (key==='blocked') return updated;
    updated.mode = fields.mode.value;
    updated.quota_sec = null;
    updated.window = null;
    if (updated.mode==='custom') {
      if (!fields.quota.validity.valid||!Number.isFinite(fields.quota.valueAsNumber)) throw Error('Nhập hạn mức nhóm từ 0 đến 1440 phút.');
      updated.quota_sec = Math.round(fields.quota.valueAsNumber*60);
    }
    if (fields.window.value==='own') {
      const days = new FormData(form).getAll('day').map(Number);
      const start = clockMinute(fields.start.value);
      const end = fields.end.value==='00:00' ? 1440 : clockMinute(fields.end.value);
      if (!days.length||!(end>start)) throw Error('Chọn ít nhất một ngày và giờ kết thúc sau giờ bắt đầu.');
      updated.window = {days,start_minute:start,end_minute:end};
    }
    return updated;
  }

  async function saveAppGroup(card, updated, legacy) {
    const scope = state, key = card.dataset.appGroup;
    if (scope.groupSaving) return;
    scope.groupSaving = true;
    const buttons = [...document.querySelectorAll('.group-toggle:not(:disabled),.group-editor button[type=submit]')];
    buttons.forEach(button=>button.disabled=true);
    try {
      const changes = {app_groups:{...scope.policy.app_groups,[key]:updated}};
      const assignedNames = new Set(Object.values(changes.app_groups).flatMap(group=>group.apps.map(app=>app.name.toLowerCase())));
      changes.entertainment_apps = (legacy??scope.policy.entertainment_apps).filter(name=>!assignedNames.has(name.toLowerCase()));
      const result = await writePolicy(scope,changes);
      Object.assign(scope.policy,changes);
      scope.version = result.version;
      if (scope===state && card.isConnected) {
        refreshGroupRow(card);
        if (key!=='games') {
          const games = document.querySelector('[data-app-group="games"]');
          refreshGroupRow(games);
          const draft = scope.groupDrafts.games;
          if (draft) {
            draft.legacy = draft.legacy.filter(name=>!assignedNames.has(name.toLowerCase()));
            games.querySelector('.group-members').innerHTML = groupMembers(draft,draft.legacy);
          } else {
            games.querySelector('.group-members').innerHTML = groupMembers(scope.policy.app_groups.games,scope.policy.entertainment_apps);
          }
        }
        notice('Đã lưu cấu hình nhóm. Đang chờ máy của con nhận quy tắc.');
      }
    } finally {
      scope.groupSaving = false;
      buttons.forEach(button=>button.disabled=false);
    }
  }

  async function groupAction(button) {
    const card = button.closest('[data-app-group]'), key = card.dataset.appGroup;
    const form = card.querySelector('form');
    try {
      if (button.dataset.removeApp!==undefined) {
        const draft = groupDraft(key), index = Number(button.dataset.removeApp);
        if (index<draft.apps.length) draft.apps.splice(index,1);
        else draft.legacy.splice(index-draft.apps.length,1);
        form.querySelector('.group-members').innerHTML = groupMembers(draft,draft.legacy);
        groupStatus(form,'Đã xóa khỏi bản nháp. Bấm Lưu cấu hình nhóm để áp dụng.');
        form.querySelector('[data-group-action="add"]').focus();
        return;
      }
      switch (button.dataset.groupAction) {
        case 'config':
          form.hidden = !form.hidden;
          button.setAttribute('aria-expanded',String(!form.hidden));
          break;
        case 'toggle': {
          const group = state.policy.app_groups[key];
          if (key!=='blocked') await saveAppGroup(card,{...group,enabled:!group.enabled});
          break;
        }
        case 'choose': form.elements.exe_file.click(); break;
        case 'add': addGroupApp(form,groupDraft(key)); break;
      }
    } catch (error) {
      if (form.hidden) notice(error.message,true);
      else groupStatus(form,error.message,true);
    }
  }
  const webSymbols = {education:'graduate',entertainment:'video',social:'social',games:'gamepad',
    age_inappropriate:'shield',shopping:'folder',unclassified:'globe',safesearch:'search'};
  const domainInputError = 'Chỉ nhập tên miền (ví dụ: facebook.com), không nhập đường dẫn.';

  function webSwitch(key, name, enabled, countText='') {
    const label = key==='safesearch' ? 'Bật SafeSearch' : 'Chặn danh mục '+name;
    return `<li class="web-category"><div class="web-category-name">
      <span class="group-icon web-icon web-icon-${key}">${icon(webSymbols[key])}</span><div><strong>${name}</strong>${countText?`<br><small class="muted">${esc(countText)}</small>`:''}</div>
      </div><button class="group-toggle" type="button" role="switch" data-web-switch="${key}"
        aria-label="${label}" aria-checked="${enabled}"><span class="group-switch" aria-hidden="true"></span>
        <span data-toggle-label>${enabled?'Bật':'Tắt'}</span></button></li>`;
  }

  function webDomainTags(domains) {
    if (!domains?.length) return '<p class="web-empty">Chưa có tên miền chặn riêng nào.</p>';
    return `<ul class="web-tags">${domains.map(host =>
      `<li class="web-tag"><span>${esc(host)}</span><button type="button" data-web-remove="${esc(host)}" aria-label="Bỏ chặn ${esc(host)}">×</button></li>`
    ).join('')}</ul>`;
  }

  function webCatalogRows(items) {
    if (!items.length) return empty('Không có tên miền nào khớp bộ lọc.');
    return items.map(item=>row(item.domain, `<span class="group-badge">${esc(categories[item.category] || item.category)}</span>`, item.default_block_6_11 ? 'Mặc định chặn cho 6–11 tuổi' : '')).join('');
  }

  function webView() {
    const counts = state.webCatalog?.counts || {};
    const categoryRows = Object.entries(categories).map(([key,name]) =>
      webSwitch(key,name,state.policy.blocked_categories.includes(key), counts[key] ? `${counts[key]} tên miền mẫu` : ''));
    categoryRows.push(webSwitch('safesearch','Bật SafeSearch',state.policy.safesearch, 'Cưỡng chế tìm kiếm an toàn'));
    const presetButton = '<button type="button" class="soft-button" data-action="web-preset-6-11">Áp dụng mặc định 6–11 tuổi</button>';
    const catalogFilter = `<div class="catalog-controls"><label><span>Tìm tên miền trong danh mục (${state.webCatalog?.total || 0} mục)</span><input id="web-catalog-search" type="search" placeholder="Ví dụ: youtube, khan, roblox..."></label><label><span>Lọc theo nhóm</span><select id="web-catalog-cat"><option value="">Tất cả nhóm</option>${Object.entries(categories).map(([k,v])=>`<option value="${k}">${v} (${counts[k]||0})</option>`).join('')}</select></label></div><div id="web-catalog-list" class="catalog-list">${webCatalogRows(state.webCatalog?.items || [])}</div>`;
    return `<div class="stack"><div class="equal-col web-layout">
      ${panel('Lọc theo danh mục',`<ul id="web-categories" class="web-category-list">${categoryRows.join('')}</ul>`,presetButton)}
      ${panel('Tên miền chặn riêng',`<form id="web-domain-form" novalidate>
        <label for="web-domain">Tên miền hoặc liên kết</label>
        <div class="web-add"><input id="web-domain" name="host" type="text" placeholder="facebook.com"
          autocomplete="off" spellcheck="false" inputmode="url" aria-describedby="web-domain-error">
          <button type="submit" class="primary">+ Thêm chặn</button></div>
        <p id="web-domain-error" role="alert" hidden></p>
        </form><div id="web-domain-tags" aria-live="polite">${webDomainTags(state.policy.blocked_domains)}</div>`)}
      </div>${panel('Bảng phân loại website tham khảo (mẫu 235 tên miền)',catalogFilter)}</div>`;
  }

  function webHostname(value) {
    const text = value.trim();
    if (!text || /[\\\s\u0000-\u001f\u007f]/u.test(text)) throw Error(domainInputError);
    const address = text.startsWith('//') ? 'https:'+text :
      /^[a-z][a-z\d+.-]*:\/\//i.test(text) ? text : 'https://'+text;
    if (!/^https?:\/\/[^/?#]/i.test(address)) throw Error(domainInputError);
    let url;
    try { url = new URL(address); } catch { throw Error(domainInputError); }
    const host = url.hostname.replace(/\.$/,'');
    if (url.username || url.password || host.length>253 || !host.includes('.') ||
        /^\d+(\.\d+){3}$/.test(host) ||
        host.split('.').some(label=>!/^[a-z\d](?:[a-z\d-]{0,61}[a-z\d])?$/i.test(label))) {
      throw Error(domainInputError);
    }
    return host;
  }

  function domainError(input, message='') {
    const error = input.form.querySelector('#web-domain-error');
    error.hidden = !message;
    error.textContent = message;
    input.setAttribute('aria-invalid',String(!!message));
  }

  async function normalizeWebInput(input) {
    domainError(input);
    if (!input.value.trim()) return;
    let host;
    try { host = webHostname(input.value); } catch (error) {
      domainError(input,error.message);
      return;
    }
    input.value = host;
    try {
      const result = await api(base()+'/web/domain?host='+encodeURIComponent(host));
      if (input.isConnected && input.value===host) input.value = result.domain;
    } catch (error) {
      if (input.isConnected && input.value===host) {
        domainError(input,error.message===domainInputError ? domainInputError : 'Chưa chuẩn hóa được tên miền. Hãy thử lại.');
      }
    }
  }

  let webSave = Promise.resolve();
  function saveWebChange(change) {
    const scope = state;
    const endpoint = base()+'/web';
    const save = webSave.then(async ()=>{
      const response = await api(endpoint,'PATCH',change);
      const {version,...updated} = response;
      const domainsChanged = JSON.stringify(scope.policy.blocked_domains)!==JSON.stringify(updated.blocked_domains);
      Object.assign(scope.policy,updated);
      scope.version = version;
      if (scope!==state || !$('#web-categories')) return;
      document.querySelectorAll('[data-web-switch]').forEach(toggle=>{
        const key = toggle.dataset.webSwitch;
        syncSwitch(toggle,key==='safesearch' ? updated.safesearch : updated.blocked_categories.includes(key));
      });
      if (domainsChanged) $('#web-domain-tags').innerHTML = webDomainTags(updated.blocked_domains);
      notice(webChangeNotice(change, updated, domainsChanged));
      $('#freshness').textContent = 'Cập nhật '+new Date().toLocaleTimeString('vi-VN');
    });
    webSave = save.catch(()=>{});
    return save;
  }

  function webChangeNotice(change, policy, domainsChanged) {
    const waiting = ' Máy của con sẽ nhận quy tắc khi đồng bộ.';
    if (change.action==='category') {
      const blocked = policy.blocked_categories.includes(change.category);
      return `Đã ${blocked?'bật':'tắt'} chặn nhóm ${categories[change.category]} trên máy chủ.`+waiting;
    }
    if (change.action==='safesearch') {
      return `Đã ${policy.safesearch?'bật':'tắt'} SafeSearch trên máy chủ.`+waiting;
    }
    if (change.action==='add_domain' && !domainsChanged) return 'Tên miền đã có trong danh sách chặn riêng.';
    return (change.action==='remove_domain' ? 'Đã bỏ chặn riêng tên miền trên máy chủ.' : 'Đã thêm tên miền vào danh sách chặn riêng trên máy chủ.')+waiting;
  }

  async function submitWebDomain(form) {
    const input = form.elements.host;
    const button = form.querySelector('button');
    if (button.disabled) return;
    domainError(input);
    button.disabled = input.readOnly = true;
    try {
      const host = webHostname(input.value);
      input.value = host;
      await saveWebChange({action:'add_domain',host});
      if (input.isConnected) input.value = '';
    } catch (error) {
      if (input.isConnected) domainError(input,error.message);
    } finally {
      button.disabled = input.readOnly = false;
    }
  }

  async function webAction(button) {
    const key = button.dataset.webSwitch;
    const host = button.dataset.webRemove;
    const enabled = button.getAttribute('aria-checked')!=='true';
    const change = key==='safesearch' ? {action:key,enabled} :
      key ? {action:'category',category:key,enabled} : {action:'remove_domain',host};
    const restoreFocus = !key && document.activeElement===button;
    button.disabled = true;
    try {
      await saveWebChange(change);
      if (restoreFocus && document.activeElement===document.body) {
        ($('#web-domain-tags button')||$('#web-domain'))?.focus();
      }
    } catch (error) {
      if (document.body.dataset.view==='web') notice(error.message,true);
    } finally {
      button.disabled = false;
    }
  }
  function commandHistory(limit) {
    if (state.commandsError) return empty('Chưa tải được trạng thái lệnh. Bấm Làm mới để thử lại.');
    const commands = (state.commands || []).slice(0,limit);
    return commands.length ? commands.map(command=>{
      const reason = command.payload?.reason ? ` · Lý do: ${command.payload.reason}` : '';
      const device = state.devices.find(item=>item.id===command.device_id)?.name || 'Thiết bị';
      return row(commandTitle(command.type,command.payload?.seconds,command.payload?.target),commandStatus(command),`${device} · ${stamp(command.created)}${reason}`);
    }).join('') : empty('Chưa có lệnh được gửi.');
  }

  function requestsView() {
    const all=new Map();
    for(const r of [...(state.week.request_history || state.week.requests),...pendingRequests()])all.set(r.device_id+'-'+r.ts,r);
    const requests=[...all.values()].sort((a,b)=>b.ts.localeCompare(a.ts));
    const labels={sent:'Đã đồng ý · Chờ máy xác nhận',acknowledged:'Máy đã nhận giờ',declined:'Không đồng ý',expired:'Hết hạn · Chưa có xác nhận'};
    const expired = new Set((state.commands || []).filter(command=>command.expired).map(command=>command.id));
    const content=requests.length?requests.map(r=>{
      const target='data-device="'+esc(r.device_id)+'" data-request="'+esc(r.ts)+'"';
      const minutes=r.requested_minutes??15;
      const isEnt = r.subject==='entertainment_time' || r.target==='entertainment';
      const status = r.status==='sent' && expired.has(r.command_id) ? 'expired' : r.status;
      const controls=labels[status]
        ? `<span class="state">${labels[status]}</span>${r.reason?`<p class="decision-reason-note">Lời nhắn: ${esc(r.reason)}</p>`:''}`
        : `<div class="request-decision-controls"><label>Gợi ý nhanh (tùy chọn)<select data-decision-preset><option value="">Chọn mẫu hoặc tự nhập bên dưới...</option><option value="Đã đến giờ nghỉ.">Đã đến giờ nghỉ.</option><option value="Em cần chuẩn bị cho buổi học.">Em cần chuẩn bị cho buổi học.</option><option value="Để em hoàn thành việc đang làm.">Để em hoàn thành việc đang làm.</option><option value="Con đã hoàn thành bài tập hôm nay.">Con đã hoàn thành bài tập hôm nay.</option></select></label><label>Lời nhắn / giải thích gửi con (tùy chọn)<input type="text" maxlength="200" data-decision-reason placeholder="Nhập lý do đồng ý hoặc giải thích vì sao chưa thể thêm giờ..."></label>
          <div class="actions"><button class="primary" data-command="add_time" ${target} data-target="${isEnt?'entertainment':'normal'}">Đồng ý +${minutes} phút${isEnt?' giải trí':''}</button><button data-command="decline" ${target}>Không đồng ý</button></div></div>`;
      return `<div class="row"><div class="row-name"><h3>Con xin thêm ${minutes} phút ${isEnt?'chơi giải trí':'dùng máy'} <span class="group-badge">${isEnt?'Giải trí':'Dùng máy'}</span></h3><small>${esc(stamp(r.ts))} · ${esc(state.devices.find(d=>d.id===r.device_id)?.name||'Thiết bị')}</small>${r.message ? `<p>Lời con nhắn: ${esc(r.message)}</p>` : ''}</div><div>${controls}</div></div>`;
    }).join(''):empty('Chưa có yêu cầu xin thêm giờ.');
    const taskOrder = {submitted: 0, pending: 1, completed: 2};
    const tasks = [...(state.tasks || [])].sort((a, b) => (taskOrder[a.status] ?? 9) - (taskOrder[b.status] ?? 9));
    const activeDevices = state.devices.filter(d=>!d.revoked);
    const submittedCount = tasks.filter(t=>t.status==='submitted').length;
    const submittedBanner = submittedCount ? `<div class="pause-banner"><div><strong>Con đã báo hoàn thành ${submittedCount} nhiệm vụ!</strong><p class="caption">Kiểm tra kết quả và bấm «Duyệt &amp; Thưởng» để cộng thêm giờ tới máy con.</p></div></div>` : '';
    const taskForm = `<form id="task-create-form"><div class="task-form-grid"><label><span>Tên nhiệm vụ cho con</span><input name="title" required maxlength="120" placeholder="Ví dụ: Làm xong 2 bài Toán"></label><label><span>Thưởng (phút)</span><input name="reward_minutes" type="number" min="1" max="120" step="1" value="15" required></label></div><label><span>Ghi chú (tùy chọn)</span><input name="note" maxlength="240" placeholder="Nhắc con tự kiểm tra lại kết quả..."></label><div class="actions"><button type="submit" class="primary">+ Giao nhiệm vụ</button></div></form>`;
    const taskRows = tasks.length ? tasks.map(t=>{
      const statusBadge = t.status==='completed'
        ? `<span class="state online">Đã thưởng +${t.reward_minutes}p</span>`
        : t.status==='submitted'
        ? `<span class="state online">Con báo đã làm xong · Chờ duyệt (+${t.reward_minutes}p)</span>`
        : `<span class="state">Đã gửi tới máy con · Chờ con làm (+${t.reward_minutes}p)</span>`;
      const childNote = t.child_note ? `<p>Lời con nhắn: ${esc(t.child_note)}</p>` : '';
      const submittedTime = t.submitted_at ? ` · Báo xong lúc ${esc(stamp(t.submitted_at))}` : '';
      const actionBtns = t.status==='submitted'
        ? `<div class="actions"><button type="button" class="primary" data-task-complete="${esc(t.id)}" ${activeDevices.length?'':'disabled'}>Duyệt &amp; Thưởng +${t.reward_minutes}p</button><button type="button" data-task-delete="${esc(t.id)}">Xóa</button></div>`
        : t.status==='pending'
        ? `<div class="actions"><button type="button" class="soft-button" data-task-complete="${esc(t.id)}" ${activeDevices.length?'':'disabled'}>Thưởng ngay +${t.reward_minutes}p</button><button type="button" data-task-delete="${esc(t.id)}">Xóa</button></div>`
        : `<button type="button" data-task-delete="${esc(t.id)}">Xóa</button>`;
      return `<div class="row"><div class="row-name"><h3>${esc(t.title)}</h3>${statusBadge}${t.note||submittedTime?`<small>${esc(t.note||'')}${submittedTime}</small>`:''}${childNote}</div><div>${actionBtns}</div></div>`;
    }).join('') : empty('Chưa có nhiệm vụ nào. Giao nhiệm vụ để thưởng thêm giờ khi con hoàn thành.');
    const taskPanel = panel('Nhiệm vụ & Thưởng giờ', submittedBanner + taskForm + (activeDevices.length ? '' : '<p class="caption">Cần ghép ít nhất một thiết bị trước khi bấm thưởng giờ.</p>') + taskRows);
    return `<div class="stack">${panel('Lời nhắn xin thêm giờ',content)}${taskPanel}${panel('Lệnh đã gửi',commandHistory())}</div>`;
  }
  function devicesView() {
    const childApp = '<p>Sau khi ghép đôi, con mở KidSafe trên máy Windows để xem thời gian, hoạt động trong ngày và xin thêm giờ.</p><p>Con không cần tài khoản web. Bấm biểu tượng KidSafe ở khay hệ thống để mở lại màn hình Hôm nay của em.</p>';
    const actions = `<div class="actions"><button class="primary" data-action="enroll">Tạo mã ghép đôi</button>
      <button type="button" data-action="pairing-profile">Tải tệp kết nối</button>
      <a class="soft-button" href="/download" hx-boost="false">Bộ cài Windows ↗</a>
      ${state.devices.some(d=>!d.revoked)?'<button data-action="allocation">Đổi phần chia offline</button>':''}</div>`;
    const revoke = state.devices.map(d => {
      if (!d.revoked) return row(d.name,`<button class="danger" data-revoke="${esc(d.id)}">Thu hồi</button>`);
      if (!d.deleted_ack) return row(d.name,'','Đã thu hồi · Chờ máy xác nhận xóa dữ liệu');
      const {effective_date,previous_weekday_sec,previous_weekend_sec} = d.allocation;
      if (effective_date>dayKey() && (previous_weekday_sec || previous_weekend_sec)) {
        return row(d.name,'','Máy đã xác nhận xóa · Có thể bỏ khỏi danh sách từ ngày kế tiếp');
      }
      return row(d.name,`<button class="danger" data-purge-device="${esc(d.id)}" data-device-name="${esc(d.name)}">Xóa khỏi danh sách</button>`,'Máy đã xác nhận xóa dữ liệu');
    }).join('');
    const awaitingReturn = state.devices.some(d => d.revoked && !d.deleted_ack && (d.allocation.weekday_sec || d.allocation.weekend_sec));
    const budgetHelp = awaitingReturn
      ? '<p>Máy đã thu hồi vẫn giữ phần giờ từng được chia. Cho máy cũ kết nối để xác nhận xóa dữ liệu và trả giờ. Phần giờ trả lại dùng được từ ngày kế tiếp.</p>'
      : '';
    const childName = $('#child-select option:checked')?.textContent || 'hồ sơ đang chọn';
    const deleteProfile = `<p>Xóa vĩnh viễn hồ sơ <strong>${esc(childName)}</strong> và toàn bộ dữ liệu trên server; các máy đang ghép sẽ nhận lệnh xóa dữ liệu cục bộ.</p><button type="button" class="danger" data-action="delete-child">Xóa toàn bộ dữ liệu của con tôi</button>`;
    return `<div class="stack">${panel('Máy của con',deviceRows()+budgetHelp+actions)}${panel('App KidSafe của con',childApp)}${panel('Thu hồi & xóa thiết bị',revoke||empty('Chưa có thiết bị để thu hồi.'))}${panel('Xóa hồ sơ con',deleteProfile)}</div>`;
  }

  function weeklyChart() {
    const buckets = (state.month?.weekly_buckets || []).slice(-4);
    if (!buckets.length) return empty('Chưa có dữ liệu 4 tuần gần đây.');
    const max = Math.max(60, ...buckets.map(b=>b.total_seconds));
    return `<div class="bar-chart report-chart week-bar-chart" role="img" aria-label="Thời gian 4 tuần gần đây">
      <div class="chart-guides" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
      ${buckets.map(b=>`<div class="day-bar">
        <span>${shortTime(b.total_seconds)}</span>
        <div class="bar-track"><svg class="bar-svg" viewBox="0 0 44 120" preserveAspectRatio="none" aria-hidden="true"><rect class="bar-fill" x="0" y="${120-b.total_seconds/max*120}" width="44" height="${b.total_seconds/max*120}"/></svg></div>
        <small>${b.start.slice(8)}/${b.start.slice(5,7)}–${b.end.slice(8)}/${b.end.slice(5,7)}</small></div>`).join('')}
    </div>`;
  }

  function reportsView() {
    const childName = $('#child-select option:checked')?.textContent || 'Hồ sơ con';
    const printHeader = `<div class="print-only-header"><h2>Báo cáo KidSafe · ${esc(childName)}</h2><p>Kỳ báo cáo: 7 ngày và 4 tuần đến ${esc(state.week.through_date || dayKey())}</p></div>`;
    const download = `<div class="report-actions"><a class="soft-button report-export" href="/api/${esc(base())}/reports.csv" download hx-boost="false">${icon('download')} Xuất CSV</a><button type="button" class="soft-button" data-action="print-report">In / Lưu PDF</button></div>`;
    const period = state.reportPeriod === 'weekly' ? 'weekly' : 'daily';
    const tabs = `<div class="report-tabs" role="group" aria-label="Chế độ biểu đồ"><button type="button" data-report-period="daily" aria-pressed="${period==='daily'}">Theo ngày (7 ngày)</button><button type="button" data-report-period="weekly" aria-pressed="${period==='weekly'}">Theo tuần (4 tuần)</button></div>`;
    const chartBody = period === 'weekly' ? weeklyChart() : chart({guides:true});
    const days = Object.entries(state.week.daily_seconds).sort().reverse().map(([day,value])=>row(day,minutes(value),`Trong đó giờ ngoại lệ: ${minutes(state.week.exception_seconds[day]||0)}`)).join('');
    const blockedStats = `<div class="summary-stats">${row('Tổng lượt bị chặn (7 ngày)', String(state.week.blocked_count || 0))}${row('Ứng dụng bị chặn', String(state.week.blocked_app_count || 0))}${row('Tên miền bị chặn', String(state.week.blocked_domain_count || 0))}</div>`;
    return `${printHeader}<div class="stack report-layout">${panel(period==='weekly'?'Thời lượng 4 tuần qua':'Thời lượng trong 7 ngày',tabs+chartBody,download)}
      ${panel('Thống kê chặn trong 7 ngày', blockedStats)}
      <div class="equal-col reports-top">${panel('10 ứng dụng dùng nhiều nhất',list(state.week.top_apps,minutes))}
      ${panel('10 tên miền truy vấn nhiều nhất',list(state.week.top_domains,n=>n+' lượt'))}</div>
      <div class="equal-col reports-top">${panel('Top ứng dụng bị chặn (7 ngày)',list(state.week.blocked_apps || [],n=>n+' lần'))}
      ${panel('Top tên miền bị chặn (7 ngày)',list(state.week.blocked_domains || [],n=>n+' lần'))}</div>
      ${panel('Theo từng ngày',days||empty('Chưa có thời lượng được đồng bộ.'))}</div>`;
  }
  const auditTitle = 'Những thay đổi liên quan đến con';
  function auditTimeline(entries, timezone) {
    if (!entries.length) return empty('Chưa có thay đổi được ghi nhận.');
    const clock = new Intl.DateTimeFormat('vi-VN',{timeZone:timezone,hour:'2-digit',minute:'2-digit',hourCycle:'h23'});
    const day = new Intl.DateTimeFormat('vi-VN',{timeZone:timezone,day:'2-digit',month:'2-digit'});
    return `<ol class="audit-timeline">${entries.slice(0,10).map(entry=>{
      const symbol = ['clock','lock','unlock','device','settings'].includes(entry.icon)?entry.icon:'settings';
      const timestamp = new Date(entry.ts);
      const dateParts = day.formatToParts(timestamp);
      const dateLabel = ['day','month'].map(part=>dateParts.find(value=>value.type===part).value).join('/');
      return `<li class="audit-item"><span class="audit-icon audit-icon-${symbol}">${icon(symbol)}</span>
        <span class="audit-message">${esc(entry.message)}</span>
        <time datetime="${esc(entry.ts)}">${esc(clock.format(timestamp)+' '+dateLabel)}</time></li>`;
    }).join('')}</ol>`;
  }

  function auditPanel() {
    return panel(auditTitle,auditTimeline(state.audit,state.policy.timezone));
  }
  function auditDetailTable() {
    const rows = state.auditFull || [];
    const offset = state.auditOffset || 0;
    if (!rows.length) return empty('Chưa có bản ghi kiểm toán nào ở trang này.');
    const body = rows.map(a => {
      const when = stamp(a.ts);
      const oldJson = a.old ? JSON.stringify(a.old) : '—';
      const newJson = a.new ? JSON.stringify(a.new) : '—';
      return `<tr><td>${esc(when)}</td><td><code>${esc(a.actor)}</code></td><td><code>${esc(a.ip)}</code></td><td><strong>${esc(a.action)}</strong></td><td><code>${esc(oldJson)}</code></td><td><code>${esc(newJson)}</code></td></tr>`;
    }).join('');
    const pager = `<div class="audit-pager"><button type="button" data-audit-page="prev" ${offset<=0?'disabled':''}>← Trang trước</button><span class="caption">Mục ${offset+1}–${offset+rows.length}</span><button type="button" data-audit-page="next" ${rows.length<10?'disabled':''}>Trang sau →</button></div>`;
    return `<div class="audit-table-wrap"><table class="audit-table"><thead><tr><th>Thời gian</th><th>Người thực hiện</th><th>IP</th><th>Hành động</th><th>Giá trị cũ</th><th>Giá trị mới</th></tr></thead><tbody>${body}</tbody></table></div>${pager}`;
  }

  function privacyView(){return `<div class="stack">${panel('Minh bạch với con',`<p>KidSafe chỉ ghi thời gian, ứng dụng và tên miền tối thiểu để thực hiện quy tắc. Không ghi nội dung chat, ảnh màn hình, phím bấm hoặc URL đầy đủ.</p><p>Dữ liệu hoạt động được giữ tối đa 90 ngày. Con có thể xem cùng dữ liệu hoạt động và các thay đổi liên quan đến mình.</p>`)}${auditPanel()}${panel('Nhật ký kiểm toán chi tiết (ai · lúc nào · IP · cũ/mới)',`<div id="audit-detail-panel">${auditDetailTable()}</div>`)}${panel('Xóa dữ liệu của con',`<p>Xóa dữ liệu trên server ngay và gửi lệnh xóa tới các máy. Máy đang offline cần kết nối lại và xác nhận. Việc xóa không thể hoàn tác.</p><button class="danger" data-action="delete-child">Xóa toàn bộ dữ liệu của con tôi</button>`)}</div>`;}

  function childEmpty(kind) {
    const apps = kind==='apps';
    const art = apps ? `<ellipse cx="44" cy="37" rx="35" ry="21" fill="#f0ebfa"/>
      <path d="M23 44c0-13 8-19 18-19 11 0 20 7 20 17 0 6-8 11-19 11-10 0-19-4-19-9Z" fill="#baa6d7"/>
      <path d="m38 32 2-15 11 8 11-6 1 14c2 12-5 16-13 16-9 0-15-5-12-17Z" fill="#d6c7ec"/>
      <path d="M44 36q2 3 5 0m5 0q2 3 5 0m-9 5 2 1 2-1m6 7c8 1 13-2 13-8" fill="none" stroke="#75598f" stroke-width="2" stroke-linecap="round"/>
      <path d="M68 21h8l-8 8h8" fill="none" stroke="#9a82b5" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>`
      : `<ellipse cx="44" cy="38" rx="35" ry="20" fill="#e9f2f6"/>
      <path d="m21 36 8-14h30l8 14v14a4 4 0 0 1-4 4H25a4 4 0 0 1-4-4Z" fill="#bcd9e6" stroke="#6c97ab" stroke-width="2" stroke-linejoin="round"/>
      <path d="M22 37h13l3 6h12l3-6h13" fill="#e9f4f7" stroke="#6c97ab" stroke-width="2" stroke-linejoin="round"/>
      <path d="M44 9v7m-9-4 3 5m15-5-3 5" stroke="#d7a65e" stroke-width="2" stroke-linecap="round"/>`;
    const message = apps ? 'Chưa thấy ứng dụng nào được dùng hôm nay.' : 'Chưa thấy trang web nào được dùng hôm nay.';
    return `<div class="child-empty"><svg viewBox="0 0 88 64" aria-hidden="true">${art}</svg><p>${message}</p></div>`;
  }

  function childView() {
    const used = state.today.normal_seconds ?? state.today.total_seconds;
    const total = Math.max(0, quota() + (state.today.extra_granted_seconds || 0));
    const remaining = Math.max(0,total-used);
    const ratio = total ? Math.min(1,remaining/total) : 0;
    const level = ratio<=.15 ? 'red' : ratio<=.35 ? 'orange' : 'green';
    const entertainment = state.today.entertainment_today;
    const missingReports = entertainment.devices_count>entertainment.reporting_devices;
    const awaitingReports = missingReports&&entertainment.reporting_devices===0;
    const entertainmentRatio = entertainment.quota_sec ? entertainment.remaining_sec/entertainment.quota_sec : 0;
    const entertainmentLabel = awaitingReports ? 'Đang chờ dữ liệu' :
      (missingReports ? 'Tạm tính còn ' : 'Còn ')+minutes(entertainment.remaining_sec);
    const bear = `<svg class="child-illustration" viewBox="0 0 160 150" aria-hidden="true">
      <circle cx="83" cy="73" r="58" fill="#fbe4a7"/>
      <path d="M25 110l-8 2m120-63 9-4M40 22l-4-8" stroke="#e1a647" stroke-width="3" stroke-linecap="round"/>
      <circle cx="48" cy="54" r="15" fill="#75a98e"/><circle cx="112" cy="54" r="15" fill="#75a98e"/>
      <circle cx="48" cy="54" r="7" fill="#b7d7ae"/><circle cx="112" cy="54" r="7" fill="#b7d7ae"/>
      <path d="M35 88c0-26 18-42 45-42s45 16 45 42c0 24-17 35-45 35S35 112 35 88Z" fill="#87b59b"/>
      <ellipse cx="80" cy="96" rx="21" ry="16" fill="#e6f0d9"/>
      <circle cx="64" cy="78" r="3.5" fill="#254840"/><circle cx="96" cy="78" r="3.5" fill="#254840"/>
      <path d="M75 91q5-4 10 0l-5 5Z" fill="#254840"/>
      <path d="M80 96q0 5-5 5m5-5q0 5 5 5" stroke="#254840" stroke-width="2" fill="none" stroke-linecap="round"/>
      <ellipse cx="53" cy="91" rx="6" ry="3" fill="#e9b8a1"/><ellipse cx="107" cy="91" rx="6" ry="3" fill="#e9b8a1"/>
    </svg>`;
    const statusLabels = {pending:'Đang chờ ba mẹ trả lời',sent:'Ba mẹ đã đồng ý · Đang gửi tới máy',acknowledged:'Đã cộng thêm giờ!',declined:'Ba mẹ chưa đồng ý'};
    const historyItems = (state.today.request_history || []).slice(0, 6).map(item => {
      const badgeCls = item.status==='declined' ? 'declined' : item.status==='pending' ? 'pending' : '';
      const mins = item.granted_minutes || item.requested_minutes || 15;
      const isEnt = item.subject==='entertainment_time' || item.target==='entertainment';
      return `<div class="child-history-item"><div><strong>Xin thêm ${mins} phút ${isEnt?'chơi giải trí':'dùng máy'}</strong><p>${esc(stamp(item.ts))}${item.reason ? ` · Ba mẹ nhắn: ${esc(item.reason)}` : ''}</p></div><span class="child-badge ${badgeCls}">${esc(statusLabels[item.status] || item.status)}</span></div>`;
    }).join('');
    const requestsPanel = panel('Lời xin thêm giờ gần đây', historyItems ? `<div class="child-history-list">${historyItems}</div>` : empty('Em chưa gửi lời xin thêm giờ nào.'));
    const tasks = state.tasks || [];
    const taskItems = tasks.slice(0, 8).map(t => {
      const badgeCls = t.status==='completed' ? '' : 'pending';
      const label = t.status==='completed' ? `Đã thưởng +${t.reward_minutes}p` : t.status==='submitted' ? `Chờ duyệt (+${t.reward_minutes}p)` : `Thưởng +${t.reward_minutes}p`;
      const childNote = t.child_note ? `<p>Lời nhắn của em: ${esc(t.child_note)}</p>` : '';
      return `<div class="child-task-item"><div><strong>${esc(t.title)}</strong>${t.note?`<p>${esc(t.note)}</p>`:''}${childNote}</div><span class="child-badge ${badgeCls}">${label}</span></div>`;
    }).join('');
    const tasksPanel = tasks.length ? panel('Nhiệm vụ của em', `<div class="child-task-list">${taskItems}</div>`) : '';
    const eyePanel = state.preferences?.eye_break_enabled
      ? `<section class="panel child-eye-card"><div><h2>Quy tắc nghỉ mắt 20-20-20</h2><p>Mỗi 20 phút dùng máy, em hãy nhìn ra xa khoảng 6 mét trong 20 giây để mắt được nghỉ ngơi nhé!</p></div><button type="button" class="primary" id="eye-break-btn" data-action="eye-break-timer">${eyeBreakTimer ? `Đang nghỉ mắt: ${eyeBreakLeft}s` : 'Nghỉ mắt 20 giây'}</button></section>`
      : '';
    const pauseUntil = state.preferences?.pause_until || 0;
    const pauseNote = pauseUntil > Date.now()/1000
      ? `<section class="panel child-eye-card"><div><h2>Ba mẹ đang bật chế độ tạm nghỉ</h2><p>Còn khoảng ${Math.max(1, Math.ceil((pauseUntil - Date.now()/1000)/60))} phút tạm nghỉ theo ghi nhận của ba mẹ.</p></div></section>`
      : '';
    return `<div class="child-today">
      ${pauseNote}${eyePanel}
      <section class="panel child-time">
        <div class="child-remaining"><h2>Thời gian hôm nay</h2>
          <div class="child-time-number"><span>Còn</span> <strong>${Math.floor(remaining/60)}</strong> <span>phút</span></div></div>
        <div class="child-time-actions">
          <progress max="1" value="${ratio}" data-child-level="${level}" aria-label="Thời gian còn lại" aria-valuetext="Còn ${minutes(remaining)}"></progress>
          <div class="child-entertainment">
            <div class="child-entertainment-label">${icon('gamepad')}<span>Giải trí (Trò chơi &amp; Video): <strong>${entertainmentLabel}</strong></span></div>
            ${awaitingReports?'':`<progress class="child-entertainment-progress" max="1" value="${entertainmentRatio}" aria-label="Thời gian giải trí còn lại" aria-valuetext="${entertainmentLabel}"></progress>`}
          </div>
        </div>
        ${bear}
        <button type="button" class="primary child-request-button" data-action="child-request"><span aria-hidden="true">✋</span> Xin thêm giờ</button>
      </section>
      <div class="equal-col child-activities">
        ${panel('Hôm nay em đã dùng gì?',state.today.top_apps.length?list(state.today.top_apps,minutes):childEmpty('apps'))}
        ${panel('Các trang em đã dùng',state.today.top_domains.length?list(state.today.top_domains,n=>n+' lượt'):childEmpty('web'))}
      </div>
      ${requestsPanel}${tasksPanel}
      <div class="child-audit">${auditPanel()}</div>
    </div>`;
  }

  function showChildRequest() {
    const preview = document.body.dataset.preview==='true';
    const canSend = !preview && (state.today.entertainment_today?.devices_count||0)>0;
    const info = preview ? 'Con gửi yêu cầu ngay trong app KidSafe trên máy Windows nhé.' :
      !canSend ? 'Nhờ bố mẹ ghép máy để em có thể xin thêm giờ nhé.' : '';
    const kinds = [
      ['more_time', 'Giờ dùng máy'],
      ['entertainment_time', 'Giờ chơi giải trí']
    ].map(([val, label]) => `<label class="child-minute-choice"><input type="radio" name="kind" value="${val}" ${val==='more_time'?'checked':''}> <span>${label}</span></label>`).join('');
    const choices = [5,10,15].map(value=>`<label class="child-minute-choice">
      <input type="radio" name="minutes" value="${value}" ${value===10?'checked':''}> <span>${value} phút</span></label>`).join('');
    modal('Xin thêm giờ',`<form id="child-request-form" data-request-key="${crypto.randomUUID()}">
      <fieldset><legend>Em muốn xin loại giờ nào?</legend><div class="child-minute-choices">${kinds}</div></fieldset>
      <fieldset><legend>Em muốn xin thêm bao nhiêu phút?</legend><div class="child-minute-choices">${choices}</div></fieldset>
      ${info?`<p>${info}</p>`:''}
      <button type="submit" class="primary child-request-button" ${canSend?'':'disabled'}>Gửi bố mẹ</button>
    </form>`);
  }
  function syncAddTimePreset(value) {
    const mins=Number.parseInt(value,10);
    const valid=Number.isInteger(mins)&&mins>=1&&mins<=1440;
    document.querySelectorAll('.quick-preset').forEach(btn=>btn.classList.toggle('active',valid&&Number(btn.dataset.presetMinutes)===mins));
    const submit=$('#quick-add-submit');
    if(submit){
      submit.textContent=valid?`Cộng +${mins} phút`:'Cộng thêm giờ';
      submit.disabled=!$('#quick-device')?.value||$('#quick-add-target')?.value==='games';
    }
    const reduce=$('#quick-reduce-submit');
    if(reduce)reduce.textContent=valid?`Giảm ${mins} phút`:'Giảm giờ';
  }
  async function refreshDeletionStatus() {
    const label = $('#deletion-status');
    if (!label) return;
    try {
      const {pending_devices:count} = await api('children/deletions');
      if (!label.isConnected) return;
      const message = count ? `Còn ${count} máy chưa xác nhận xóa dữ liệu cục bộ. Máy mất kết nối cần đồng bộ lại.` :
        'Hiện không có máy nào đang chờ xác nhận xóa dữ liệu của hồ sơ đã xóa.';
      if (label.textContent!==message) label.textContent = message;
    } catch {
      if (label.isConnected) label.textContent = 'Chưa kiểm tra được xác nhận từ các máy. Bấm Làm mới để thử lại.';
    }
  }
  async function load({background=false}={}) {
    if(background&&(loading||backgroundRefreshBlocked())){scheduleRefresh();return;}
    const selectedQuick=$('#quick-device')?.value;
    const draftAdd=background?{minutes:$('#quick-add-minutes')?.value,reason:$('#quick-add-reason')?.value,target:$('#quick-add-target')?.value}:null;
    const draftRequests=background?Object.fromEntries([...document.querySelectorAll('.row [data-decision-reason]')].map(el=>{const btn=el.closest('.row')?.querySelector('[data-request]');return btn?[btn.dataset.device+'-'+btn.dataset.request,el.value]:null;}).filter(Boolean)):null;
    clearTimeout(timer);
    if(location.pathname.startsWith('/app/')) {
      document.body.dataset.view=location.pathname.split('/').pop();
      document.body.dataset.child=new URLSearchParams(location.search).get('child')||document.body.dataset.child;
    }
    const view=document.body.dataset.view, child=document.body.dataset.child, screen=$('#screen');
    if(!view||view==='login'||!screen)return;
    const sequence=++loadSequence;
    if(view==='privacy')refreshDeletionStatus();
    if(!child) {
      loading=false;
      updateSidebarRequests();
      screen.innerHTML=view==='child'?panel('Chưa có hồ sơ','<p>Nhờ bố mẹ tạo hồ sơ cho em nhé.</p>'):panel('Bắt đầu cùng con',`<p>Thêm hồ sơ, đặt lịch phù hợp rồi ghép máy của con. Mỗi con có hạn mức dùng chung cho các thiết bị.</p><button class="primary" data-action="add-child">Thêm hồ sơ đầu tiên</button>`);
      screen.removeAttribute('aria-busy');
      if($('#freshness'))$('#freshness').textContent='Chưa chọn hồ sơ';
      if(view==='privacy')scheduleRefresh();
      return;
    }
    loading=true;
    const scope='children/'+child;
    const current=()=>sequence===loadSequence&&screen===$('#screen')&&view===document.body.dataset.view&&child===document.body.dataset.child;
    try {
      const [p,devices,today,week,audit,childAccount,webCatalog,month,auditFull,tasks,observedApps]=await Promise.all([
        api(scope+'/policy'),view==='child'?[]:api(scope+'/devices'),api(scope+'/reports?days=1'),
        view==='child'?null:api(scope+'/reports?days=7'),['child','privacy'].includes(view)?api(scope+'/audit/recent'):[],
        view==='devices'?api(scope+'/account'):null,
        view==='web'?api('web/catalog?limit=60'):null,
        view==='reports'?api(scope+'/reports?days=28'):null,
        view==='privacy'?api(scope+'/audit?offset='+(state.auditOffset||0)+'&limit=10'):null,
        ['requests','child'].includes(view)?api(scope+'/tasks'):null,
        view==='apps'?api(scope+'/apps/observed'):null
      ]);
      if(!current())return;
      const next={policy:p.policy,policyStats:p.stats,preferences:p.preferences||{eye_break_enabled:false,pause_until:0},version:p.version,devices,today,week,audit,childAccount,webCatalog,month,auditFull,auditOffset:state.auditOffset||0,reportPeriod:state.reportPeriod||'daily',tasks,observedApps:Array.isArray(observedApps)?observedApps:[]};
      if(['requests','quick-control'].includes(view)) {
        try{next.commands=await api(scope+'/commands');}catch{next.commandsError=true;}
      }
      if(!current())return;
      // A control can receive focus while the network request is in flight.
      if(background&&backgroundRefreshBlocked()){scheduleRefresh();return;}
      const prevSubmitted = state.week?.submitted_task_count ?? null;
      state=next;
      const renderers={overview,'quick-control':quickControlView,time:timeView,apps:appView,web:webView,requests:requestsView,devices:devicesView,reports:reportsView,privacy:privacyView,child:childView};
      screen.innerHTML=renderers[view]();
      if(week) updateSidebarRequests((week.pending_request_count ?? pendingRequests().length) + (week.submitted_task_count || 0));
      if(background && prevSubmitted !== null && (week?.submitted_task_count || 0) > prevSubmitted) {
        notice('Con vừa báo hoàn thành nhiệm vụ! Hãy kiểm tra và duyệt thưởng giờ ở mục Yêu cầu từ con.');
      }
      if(selectedQuick&&[...($('#quick-device')?.options||[])].some(option=>option.value===selectedQuick))$('#quick-device').value=selectedQuick;
      if(draftAdd){
        if($('#quick-add-target')&&draftAdd.target!=null)$('#quick-add-target').value=draftAdd.target;
        if($('#quick-add-minutes')&&draftAdd.minutes!=null){$('#quick-add-minutes').value=draftAdd.minutes;syncAddTimePreset(draftAdd.minutes);}
        if($('#quick-add-reason')&&draftAdd.reason!=null)$('#quick-add-reason').value=draftAdd.reason;
      }
      if(draftRequests){
        document.querySelectorAll('.row [data-decision-reason]').forEach(el=>{
          const btn=el.closest('.row')?.querySelector('[data-request]');
          const key=btn?btn.dataset.device+'-'+btn.dataset.request:'';
          if(key&&key in draftRequests&&draftRequests[key])el.value=draftRequests[key];
        });
      }
      quickTargetStatus();
      if(view==='time')validateTimeSettings();
      screen.removeAttribute('aria-busy');
      if(['overview','devices','quick-control','requests','reports','child','apps','privacy'].includes(view))scheduleRefresh();
      if($('#freshness'))$('#freshness').textContent='Cập nhật '+new Date().toLocaleTimeString('vi-VN');
    } catch(error) {
      if(!current())return;
      if(background){notice('Chưa cập nhật được dữ liệu. Thông tin lần trước vẫn được giữ.',true);scheduleRefresh();return;}
      updateSidebarRequests();
      notice(error.message,true);
      screen.innerHTML=panel('Chưa tải được dữ liệu',`<p>Dữ liệu chưa được cập nhật. Kiểm tra kết nối rồi thử lại nhé.</p><button data-action="refresh">Thử lại</button>`);
      screen.removeAttribute('aria-busy');
    } finally {
      if(sequence===loadSequence)loading=false;
    }
  }
  async function savePolicy(changes) {
    const scope = state;
    const result = await writePolicy(scope,changes);
    if(state!==scope)return;
    Object.assign(scope.policy,changes);
    scope.version = result.version;
    notice('Đã lưu quy tắc. Đang chờ máy của con nhận và áp dụng.');
    await load();
  }
  function modal(title,body,kind=''){sidebarOpen(false);const dialog=$('#modal');dialog.classList.toggle('audit-modal',kind==='audit');$('#modal-content').innerHTML=`<h2 id="modal-title">${esc(title)}</h2>${body}`;if(!dialog.open)dialog.showModal();$('#modal input')?.focus();}
  function childAccountDialog() {
    const username = state.childAccount?.username;
    const newPassword = '<label>Mật khẩu mới · ít nhất 10 ký tự<input name="password" type="password" required minlength="10" maxlength="1024" autocomplete="new-password"></label>';
    if (username) {
      modal('Làm mới mật khẩu của con',`<form id="child-password-form"><p>Tài khoản <strong>${esc(username)}</strong> sẽ cần đăng nhập lại sau khi đổi mật khẩu.</p>
        ${newPassword}<label>Nhập lại mật khẩu mới<input name="confirm_password" type="password" required minlength="10" maxlength="1024" autocomplete="new-password"></label>
        <button class="primary" type="submit">Lưu mật khẩu mới</button></form>`);
    } else {
      modal('Tạo tài khoản cho con',`<form id="account-form"><label>Tài khoản<input name="username" required maxlength="100" autocomplete="off"></label>${newPassword}<button class="primary" type="submit">Tạo tài khoản</button></form>`);
    }
  }

  async function downloadPairingProfile(button) {
    const message = button.closest('dialog')?.querySelector('#pairing-file-message');
    if (message) message.textContent = '';
    button.disabled = true;
    try {
      const response = await fetch('/app/pairing-profile');
      if (!response.ok) {
        const {detail} = await response.json().catch(() => ({}));
        throw Error(detail || 'Chưa tải được tệp kết nối.');
      }
      const url = URL.createObjectURL(await response.blob());
      const link = document.createElement('a');
      link.href = url;
      link.download = 'KidSafe-ket-noi.kidsafe';
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (error) {
      if (message?.isConnected) {
        message.textContent = error.message;
      } else {
        notice(error.message, true);
      }
    } finally {
      button.disabled = false;
    }
  }

  function showPairingCode(result, started) {
    const code = String(result.code || '').replace(/[^A-Z0-9]/gi, '').toUpperCase();
    const childScope = document.body.dataset.child;
    const knownIds = new Set((state.devices || []).map(d => d.id));
    const share = result.available_share;
    const carryover = Number(result.carryover_sec || 0);
    const noShare = share && !share.weekday_sec && !share.weekend_sec;
    $('#modal-content').innerHTML = `<h2 id="modal-title">Mã ghép đôi 8 ký tự</h2>
      <div class="pairing-code-box"><div class="enroll-code" id="pairing-code">${esc(code)}</div>
      <p id="pairing-countdown"></p>
      <div class="pairing-actions"><button type="button" id="copy-pairing-code">Sao chép mã</button><button type="button" data-action="enroll" hidden>Tạo mã mới</button></div></div>
      <p class="caption pairing-code-help">Chọn tệp kết nối và nhập đủ 8 ký tự liền nhau này trong bộ cài KidSafe trên máy của con.</p>
      ${carryover > 0 ? `<p class="pairing-carryover">Hôm nay máy mới sẽ tự động tiếp tục dùng <strong>${minutes(carryover)}</strong> còn lại của hồ sơ.</p>` : ''}
      ${share ? `<p>Phần giờ mặc định từ ngày tới: ${minutes(share.weekday_sec)} ngày thường, ${minutes(share.weekend_sec)} cuối tuần.
        ${noShare && !carryover ? 'Máy mới sẽ khóa khi con đăng nhập nếu chưa được cấp giờ. Nếu đang cài lại trên cùng máy, hãy kiểm tra phần giờ mà lần ghép trước còn giữ.' : ''}</p>` : ''}
      <button type="button" data-action="pairing-profile">Tải tệp kết nối</button>
      <p id="pairing-file-message" role="alert"></p>`;
    const dialog = $('#modal'), timerLabel = $('#pairing-countdown'), codeLabel = $('#pairing-code'), copyBtn = $('#copy-pairing-code');
    copyBtn?.addEventListener('click', async () => {
      try {
        if (navigator.clipboard?.writeText) {
          await navigator.clipboard.writeText(code);
        } else {
          const tmp = document.createElement('textarea');
          tmp.value = code;
          document.body.appendChild(tmp);
          tmp.select();
          document.execCommand('copy');
          tmp.remove();
        }
        copyBtn.textContent = 'Đã sao chép';
        setTimeout(() => { if (copyBtn.isConnected) copyBtn.textContent = 'Sao chép mã'; }, 2000);
      } catch {
        notice('Không thể tự động sao chép, hãy chọn và chép mã: ' + code);
      }
    });
    const deadline = started + result.expires_in*1000;
    let checking = false;
    const stopAll = () => { clearInterval(interval); clearInterval(poll); };
    const update = () => {
      if (!dialog.open||!timerLabel.isConnected) { stopAll(); return; }
      const seconds = Math.max(0,Math.ceil((deadline-performance.now())/1000));
      const text = seconds ? 'Mã hết hạn sau '+String(Math.floor(seconds/60)).padStart(2,'0')+':'+String(seconds%60).padStart(2,'0')+' phút' : 'Mã đã hết hạn';
      if (timerLabel.textContent!==text) timerLabel.textContent = text;
      if (seconds===0) {
        stopAll();
        codeLabel.textContent = '';
        codeLabel.hidden = true;
        if (copyBtn) copyBtn.hidden = true;
        const renewBtn = dialog.querySelector('[data-action="enroll"]');
        if (renewBtn) renewBtn.hidden = false;
      }
    };
    const poll = setInterval(async () => {
      if (!dialog.open || !codeLabel.isConnected || checking || document.body.dataset.child !== childScope) return;
      checking = true;
      try {
        const devices = await api('children/' + childScope + '/devices');
        const paired = devices.find(d => !knownIds.has(d.id));
        if (paired && dialog.open && codeLabel.isConnected) {
          stopAll();
          $('#modal-content').innerHTML = `<h2 id="modal-title">Đã kết nối thiết bị</h2>
            <p class="pairing-code-help">Thiết bị <strong>${esc(paired.name)}</strong> đã ghép đôi thành công.</p>
            ${!paired.allocation.weekday_sec && !paired.allocation.weekend_sec ? '<p>Máy vừa ghép chưa được chia giờ. Ba mẹ có thể đổi phần chia trong Thiết bị hoặc cộng giờ cho hôm nay trong Điều khiển nhanh.</p>' : ''}
            <div class="actions"><button type="button" class="primary" data-action="close-modal">Xong</button></div>`;
          load();
        }
      } catch {
        // Keep waiting until timeout or manual refresh.
      } finally {
        checking = false;
      }
    }, 2000);
    const interval = setInterval(update,250);
    update();
    dialog.querySelector('.dialog-close')?.focus();
  }

  async function showAudit() {
    accountMenu(false,true);
    if (!document.body.dataset.child) {
      notice('Hãy chọn hồ sơ của con trước.');
      return;
    }
    const endpoint = base()+'/audit/recent', timezone = state.policy?.timezone||'Asia/Ho_Chi_Minh';
    modal(auditTitle,'<div id="audit-modal-list" tabindex="0" role="region" aria-label="Danh sách thay đổi"><p role="status">Đang tải những thay đổi liên quan đến con…</p></div>','audit');
    const content = $('#audit-modal-list'), dialog = $('#modal');
    try {
      const entries = await api(endpoint);
      if (dialog.open && content.isConnected) content.innerHTML = auditTimeline(entries,timezone);
    } catch (error) {
      if (dialog.open && content.isConnected) {
        content.innerHTML = `<p role="alert">${esc(error.message)}</p><button data-action="show-audit">Thử lại</button>`;
      }
    }
  }
  function confirmDeletion() {
    accountMenu(false,true);
    if(!document.body.dataset.child){notice('Hãy chọn hồ sơ của con trước.');return;}
    const name=$('#child-select option:checked')?.textContent||'hồ sơ đang chọn';
    modal('Xóa hồ sơ và dữ liệu của con',`<form id="delete-child-confirm"><p>Hồ sơ <strong>${esc(name)}</strong> và toàn bộ dữ liệu đã lưu trên máy chủ sẽ bị xóa. Các máy của con cần kết nối để nhận lệnh xóa dữ liệu cục bộ.</p><p>Việc này không thể hoàn tác.</p><div class="dialog-actions"><button type="button" data-action="cancel-delete">Hủy</button><button type="submit" class="danger primary">Xóa toàn bộ dữ liệu của con</button></div></form>`);
    $('#modal [data-action="cancel-delete"]').focus();
  }
  function confirmRevokeDevice(deviceId, deviceName) {
    modal('Thu hồi quyền kết nối thiết bị', `<form id="revoke-device-form" data-device-id="${esc(deviceId)}"><p>Bạn sắp thu hồi máy <strong>${esc(deviceName)}</strong>.</p><p>Thiết bị sẽ bị ngắt kết nối và nhận lệnh xóa dữ liệu cục bộ KidSafe. Nếu máy đang offline, lệnh sẽ chạy khi kết nối lại. Phần giờ đã chia cho máy này được giữ lại cho đến khi máy xác nhận xóa.</p><div class="dialog-actions"><button type="button" data-action="close-modal">Hủy</button><button type="submit" class="danger primary">Thu hồi thiết bị</button></div></form>`);
    $('#modal [data-action="close-modal"]').focus();
  }
  function confirmPurgeDevice(deviceId, deviceName) {
    modal('Xóa thiết bị khỏi danh sách', `<form id="purge-device-form" data-device-id="${esc(deviceId)}"><p>Bạn sắp xóa vĩnh viễn bản ghi của máy <strong>${esc(deviceName)}</strong> và lịch sử của máy đó trên máy chủ.</p><p>Thao tác này không thể hoàn tác.</p><div class="dialog-actions"><button type="button" data-action="close-modal">Hủy</button><button type="submit" class="danger primary">Xóa khỏi danh sách</button></div></form>`);
    $('#modal [data-action="close-modal"]').focus();
  }
  async function showAccountSecurity() {
    accountMenu(false, true);
    modal('Bảo mật tài khoản & Xác thực 2 bước', '<p role="status">Đang tải thông tin tài khoản…</p>');
    try {
      const me = await api('auth/me');
      if (!$('#modal')?.open) return;
      const totpSection = me.totp_enabled
        ? `<div class="security-section"><h3>Xác thực 2 bước (TOTP): <span class="state online">Đang bật</span></h3>
            <p class="caption">Tài khoản yêu cầu mã 6 chữ số từ ứng dụng Authenticator khi đăng nhập.</p>
            <form id="totp-disable-form"><label>Mật khẩu hiện tại<input name="password" type="password" required autocomplete="current-password"></label><label>Mã 6 chữ số hiện tại<input name="code" type="text" inputmode="numeric" maxlength="6" pattern="[0-9]{6}" required></label><div class="actions"><button type="submit" class="danger">Tắt xác thực 2 bước</button></div></form></div>`
        : `<div class="security-section"><h3>Xác thực 2 bước (TOTP): <span class="state">Đang tắt</span></h3>
            <p class="caption">Bật xác thực 2 bước bằng Google Authenticator hoặc Microsoft Authenticator để bảo vệ tài khoản phụ huynh.</p>
            <div id="totp-setup-area"><button type="button" class="soft-button" data-action="totp-setup">Thiết lập mã QR xác thực 2 bước</button></div></div>`;
      $('#modal-content').innerHTML = `<h2 id="modal-title">Bảo mật tài khoản (${esc(me.username)})</h2>
        <form id="change-password-form"><h3>Đổi mật khẩu phụ huynh</h3>
          <label>Mật khẩu hiện tại<input name="current_password" type="password" required autocomplete="current-password"></label>
          <label>Mật khẩu mới (ít nhất 10 ký tự)<input name="new_password" type="password" required minlength="10" maxlength="1024" autocomplete="new-password"></label>
          <label>Nhập lại mật khẩu mới<input name="confirm_password" type="password" required minlength="10" maxlength="1024" autocomplete="new-password"></label>
          <div class="actions"><button type="submit" class="primary">Lưu mật khẩu mới</button></div>
        </form>${totpSection}`;
    } catch (error) {
      if ($('#modal')?.open) $('#modal-content').innerHTML = `<h2 id="modal-title">Bảo mật tài khoản</h2><p class="form-error">${esc(error.message)}</p>`;
    }
  }
  async function deleteChild() {
    const id=document.body.dataset.child;
    if(!id)throw Error('Chưa chọn hồ sơ của con.');
    const result=await api(base(),'DELETE');
    clearTimeout(timer);
    $('#modal').close();
    document.body.dataset.child='';
    updateSidebarRequests();
    history.replaceState(null,'','/app/'+document.body.dataset.view);
    $('#child-select option[value="'+CSS.escape(id)+'"]')?.remove();
    if($('#child-select'))$('#child-select').value='';
    if($('#freshness'))$('#freshness').textContent='Chưa chọn hồ sơ';
    document.querySelectorAll('#navigation a[href*="?child="]').forEach(link=>link.href=link.pathname);
    document.querySelectorAll('#account-menu [data-action="show-audit"],#account-menu [data-action="rename-child"],#account-menu [data-action="delete-child"]').forEach(b=>b.disabled=true);
    $('.child-preview')?.setAttribute('href','/child');
    $('#screen').innerHTML=panel('Đã xóa hồ sơ và dữ liệu trên máy chủ',`<p>${result.pending_devices.length
      ? `Còn ${result.pending_devices.length} máy chờ xác nhận xóa dữ liệu cục bộ.`
      : 'Không có máy nào cần xác nhận thêm.'}</p><div class="actions"><a class="soft-button" href="/app/privacy">Theo dõi xác nhận xóa</a><a class="soft-button" href="/app/overview">Về Tổng quan</a></div>`);
    notice('');
    refreshDeletionStatus();
    state={};
  }
  async function sendCommand(button) {
    const type=button.dataset.command||button.dataset.quickCommand;
    const deviceId=button.dataset.device||$('#quick-device')?.value;
    const device=state.devices.find(d=>d.id===deviceId&&!d.revoked);
    if(!device)throw Error('Hãy chọn một máy chưa bị thu hồi.');
    const quickCard=button.closest('.quick-add-card');
    let extraMinutes;
    let targetKind=button.dataset.target||'normal';
    let reason=(button.closest('.row')?.querySelector('[data-decision-reason]')?.value||'').trim();
    if((type==='add_time'||type==='reduce_time')&&quickCard){
      const raw=quickCard.querySelector('#quick-add-minutes')?.value||'';
      const parsed=Number(raw);
      if(!Number.isInteger(parsed)||parsed<1||parsed>1440)throw Error('Nhập số phút hợp lệ (từ 1 đến 1440 phút).');
      extraMinutes=parsed;
      targetKind=quickCard.querySelector('#quick-add-target')?.value||'normal';
      reason=(quickCard.querySelector('#quick-add-reason')?.value||'').trim();
    }
    button.disabled=true;
    const key=button.dataset.request?'request-'+deviceId+'-'+button.dataset.request:crypto.randomUUID();
    if(type==='decline'){
      await api(base()+'/requests/decline','POST',{device_id:deviceId,request_ts:button.dataset.request,reason});
      notice('Đã lưu phản hồi. Con sẽ nhận khi máy đồng bộ.');
      await load();
      return;
    }
    const payload={device_id:deviceId,type,...(extraMinutes!==undefined?{minutes:extraMinutes}:{}),...((type==='add_time'||type==='reduce_time')&&targetKind!=='normal'?{target:targetKind}:{}),...(reason?{reason}:{})};
    const command=await api(base()+'/commands','POST',payload,{'Idempotency-Key':key.slice(0,128)});
    notice('Đã gửi '+commandTitle(type,command.payload?.seconds,command.payload?.target).toLowerCase()+' đến '+device.name+'. Đang chờ thiết bị xác nhận.');
    await load();
    if($('#quick-device')){$('#quick-device').value=deviceId;quickTargetStatus();}
  }
  function deviceOptions(){return state.devices.filter(d=>!d.revoked).map(d=>`<option value="${esc(d.id)}">${esc(d.name)}</option>`).join('');}
  document.addEventListener('click',event=>{
    if(event.target.closest('#navigation a[href]'))sidebarOpen(false,false);
    if(!event.target.closest('.sidebar-foot'))accountMenu(false);
  });
  document.addEventListener('keydown',event=>{
    const toggle=$('[data-action="account-menu"]'), menu=$('#account-menu');
    if(!menu||!toggle)return;
    if(event.key==='Escape'&&!menu.hidden){event.preventDefault();accountMenu(false,true);return;}
    if(event.target===toggle&&event.key==='ArrowDown'){event.preventDefault();accountMenu(true);return;}
    if(menu.hidden||!menu.contains(event.target))return;
    const items=[...menu.querySelectorAll('button:not(:disabled)')],current=items.indexOf(event.target);
    if(['ArrowDown','ArrowUp','Home','End'].includes(event.key)){
      event.preventDefault();
      const next=event.key==='Home'?0:event.key==='End'?items.length-1:(current+(event.key==='ArrowDown'?1:-1)+items.length)%items.length;
      items[next]?.focus();
    }else if(event.key==='Tab')accountMenu(false,true);
  });
  document.addEventListener('close',event=>{if(event.target?.id==='modal'&&document.body.dataset.view==='devices')load({background:true});},true);
  document.addEventListener('submit',async event=>{const form=event.target;if(!form.id||form.method==='dialog')return;event.preventDefault();
    if(form.id==='schedule-range-form'){applyScheduleRange(form,event.submitter?.value!=='block');return;}
    if(form.id==='web-domain-form'){await submitWebDomain(form);return;}
    if(form.id==='task-create-form'){
      const button=form.querySelector('button[type=submit]'); if(button)button.disabled=true;
      try {
        const f=new FormData(form);
        await api(base()+'/tasks','POST',{title:String(f.get('title')||'').trim(),note:String(f.get('note')||'').trim(),reward_minutes:Number(f.get('reward_minutes'))});
        notice('Đã lưu nhiệm vụ. Con sẽ thấy trong Nhiệm vụ của em khi máy đồng bộ.');
        await load();
      } catch(error){ notice(error.message,true); } finally { if(button)button.disabled=false; }
      return;
    }
    if(form.dataset.groupForm){
      const key=form.dataset.groupForm;
      try {
        await saveAppGroup(form.closest('[data-app-group]'),readGroupSettings(form,key),key==='games'?groupDraft(key).legacy:undefined);
        groupStatus(form,'Đã lưu cấu hình nhóm.');
      } catch(error) { groupStatus(form,error.message,true); }
      return;
    }
    if(form.id==='quota-form'){if(!validateTimeSettings())return;form.dataset.saving='true';}const button=form.querySelector('button[type=submit],button:not([type])');if(button)button.disabled=true;const f=new FormData(form);try{switch(form.id){case 'login-form':{const result=await api('auth/login','POST',Object.fromEntries(f));sessionStorage.setItem('ks-csrf',result.csrf_token);location.href=result.role==='child-view'?'/child':'/app/overview';break;}case 'new-child':{const result=await api('children','POST',{name:f.get('name')});location.href='/app/devices?child='+result.id;break;}case 'quota-form':await saveTimeSettings(quotaDraft(form));break;case 'apps-form':{const apps=String(f.get('rules')).split('\n').filter(s=>s.trim()).map(line=>{const parts=line.split(',').map(x=>x.trim());if(parts.length!==2||!/^\w[\w. -]*\.exe$/i.test(parts[0])||!/^[a-f\d]{64}$/i.test(parts[1]))throw Error('Mỗi dòng cần tên .exe và mã SHA-256 gồm 64 ký tự, phân cách bằng dấu phẩy.');return {name:parts[0],sha256:parts[1].toLowerCase()};});await savePolicy({app_mode:f.get('mode'),apps});break;}case 'enroll-form':{
      if(!f.get('consent'))throw Error('Cần xác nhận sự đồng ý trước khi ghép máy.');
      const started=performance.now();
      const result=await api(base()+'/enroll-codes','POST',{consent:true});
      if(form.isConnected&&$('#modal').open)showPairingCode(result,started);
      break;
    }case 'account-form':{
      await api(base()+'/account','POST',Object.fromEntries(f));
      $('#modal').close();
      notice('Đã tạo tài khoản cho con.');
      await load();
      break;
    }case 'child-password-form':{
      if(f.get('password')!==f.get('confirm_password'))throw Error('Hai mật khẩu chưa khớp.');
      await api(base()+'/account/password','PUT',{password:f.get('password')});
      form.reset();
      $('#modal').close();
      notice('Đã làm mới mật khẩu. Con cần đăng nhập lại.');
      break;
    }case 'holiday-form':{
      const dates = [...new Set(f.getAll('holiday').filter(Boolean))].sort();
      await saveTimeSettings({holiday_dates:dates});
      break;
    }case 'child-request-form':{
      if(document.body.dataset.preview==='true'||!(state.today.entertainment_today?.devices_count>0))return;
      const requested=Number(f.get('minutes'));
      const kind=f.get('kind')==='entertainment_time'?'entertainment_time':'more_time';
      await api(base()+'/requests','POST',{minutes:requested,kind},{'Idempotency-Key':form.dataset.requestKey+'-'+kind+'-'+requested});
      $('#modal').close();
      notice('Đã gửi lời xin thêm '+requested+' phút '+(kind==='entertainment_time'?'chơi giải trí ':'dùng máy ')+'cho bố mẹ.');
      break;
    }case 'delete-child-confirm':await deleteChild();break;
    case 'rename-child-form':{
      const renamed=await api(base(),'PATCH',{name:String(f.get('name')||'').trim()});
      const opt=$('#child-select option[value="'+CSS.escape(renamed.id)+'"]');
      if(opt)opt.textContent=renamed.name;
      $('#modal').close();
      notice('Đã đổi tên hồ sơ thành '+renamed.name+'.');
      await load();
      break;
    }
    case 'revoke-device-form':{
      await api(base()+'/devices/'+form.dataset.deviceId,'DELETE');
      $('#modal').close();
      notice('Đã thu hồi quyền kết nối. Đang chờ máy xác nhận xóa dữ liệu.');
      await load();
      break;
    }
    case 'purge-device-form':{
      await api(base()+'/devices/'+form.dataset.deviceId+'/purge','DELETE');
      $('#modal').close();
      notice('Đã xóa thiết bị đã thu hồi khỏi danh sách.');
      await load();
      break;
    }
    case 'change-password-form':{
      if(f.get('new_password')!==f.get('confirm_password'))throw Error('Hai mật khẩu mới chưa khớp.');
      await api('auth/password','POST',{current_password:f.get('current_password'),new_password:f.get('new_password'),confirm_password:f.get('confirm_password')});
      form.reset();
      notice('Đã đổi mật khẩu phụ huynh và đăng xuất các phiên khác.');
      $('#modal').close();
      break;
    }
    case 'totp-enable-form':{
      await api('auth/totp/enable','POST',{code:String(f.get('code')||'').trim()});
      notice('Đã bật xác thực 2 bước (TOTP).');
      await showAccountSecurity();
      break;
    }
    case 'totp-disable-form':{
      await api('auth/totp/disable','POST',{password:f.get('password'),code:String(f.get('code')||'').trim()});
      notice('Đã tắt xác thực 2 bước (TOTP).');
      await showAccountSecurity();
      break;
    }
    case 'allocation-form':await api(base()+'/allocation','PUT',{device_id:f.get('device'),weekday_sec:Number(f.get('weekday'))*60,weekend_sec:Number(f.get('weekend'))*60});$('#modal').close();notice('Đã gửi thay đổi phần chia. Phần giảm cần máy xác nhận; xem trạng thái lệnh trước khi cấp lại.');await load();break;}}catch(error){notice(error.message,true);if($('#modal')?.open){let note=$('#modal-content .form-error');if(!note){note=document.createElement('p');note.className='form-error';note.setAttribute('role','alert');$('#modal-content').append(note);}note.textContent=error.message;}}finally{if(form.id==='quota-form'){delete form.dataset.saving;if(form.isConnected)validateTimeSettings();}else if(button)button.disabled=false;}});
  document.addEventListener('click',async event=>{const button=event.target.closest('button');if(!button)return;if(button.dataset.webSwitch||button.dataset.webRemove){await webAction(button);return;}if(button.dataset.groupAction||button.dataset.removeApp!==undefined){await groupAction(button);return;}try{if(button.hasAttribute('data-day')){const day=Number(button.dataset.day),slot=Number(button.dataset.slot);const row=state.scheduleDraft[day];row[slot]=!row[slot];button.setAttribute('aria-pressed',String(row[slot]));validateTimeSettings();return;}if(button.dataset.presetMinutes){const input=$('#quick-add-minutes');if(input){input.value=button.dataset.presetMinutes;syncAddTimePreset(input.value);}return;}if(button.dataset.command||button.dataset.quickCommand){await sendCommand(button);return;}
    if(button.dataset.reportPeriod){state.reportPeriod=button.dataset.reportPeriod;$('#screen').innerHTML=reportsView();return;}
    if(button.dataset.auditPage){
      const nextOffset=Math.max(0,(state.auditOffset||0)+(button.dataset.auditPage==='next'?10:-10));
      state.auditOffset=nextOffset;
      state.auditFull=await api(base()+'/audit?offset='+nextOffset+'&limit=10');
      if($('#audit-detail-panel'))$('#audit-detail-panel').innerHTML=auditDetailTable();
      return;
    }
    if(button.dataset.taskComplete){
      const res=await api(base()+'/tasks/'+button.dataset.taskComplete+'/complete','POST',{});
      notice(res.duplicate?'Nhiệm vụ đã được thưởng trước đó.':'Đã duyệt và gửi thưởng +'+res.task.reward_minutes+' phút tới máy con.');
      await load();return;
    }
    if(button.dataset.taskDelete){
      await api(base()+'/tasks/'+button.dataset.taskDelete,'DELETE');
      notice('Đã xóa nhiệm vụ.');await load();return;
    }
    if(button.dataset.revoke){const target=state.devices.find(d=>d.id===button.dataset.revoke);confirmRevokeDevice(button.dataset.revoke,target?.name||'thiết bị này');return;}
    if(button.dataset.purgeDevice){confirmPurgeDevice(button.dataset.purgeDevice,button.dataset.deviceName||'thiết bị này');return;}
    switch(button.dataset.action){case 'account-menu':accountMenu($('#account-menu').hidden);break;case 'show-audit':await showAudit();break;case 'account-security':await showAccountSecurity();break;case 'rename-child':{accountMenu(false,true);if(!document.body.dataset.child){notice('Hãy chọn hồ sơ của con trước.');return;}const currentName=$('#child-select option:checked')?.textContent||'';modal('Đổi tên hồ sơ của con',`<form id="rename-child-form"><label>Tên mới của con<input name="name" value="${esc(currentName)}" required maxlength="80" autocomplete="off"></label><div class="dialog-actions"><button type="button" data-action="close-modal">Hủy</button><button type="submit" class="primary">Lưu tên mới</button></div></form>`);break;}case 'totp-setup':{const setup=await api('auth/totp/setup','POST',{});const area=$('#totp-setup-area');if(area)area.innerHTML=`<div class="totp-qr-box"><img src="${setup.qr_data_uri}" width="156" height="156" alt="Mã QR thiết lập TOTP"><div><p class="caption">Quét mã QR bằng ứng dụng Authenticator hoặc nhập mã thủ công:</p><code class="totp-secret-code">${esc(setup.secret)}</code></div></div><form id="totp-enable-form"><label>Nhập mã 6 chữ số để kích hoạt<input name="code" type="text" inputmode="numeric" maxlength="6" pattern="[0-9]{6}" required placeholder="000000"></label><div class="actions"><button type="submit" class="primary">Xác nhận và bật 2FA</button></div></form>`;break;}case 'web-preset-6-11':{const updated=await api(base()+'/web/preset-6-11','POST',{});Object.assign(state.policy,{blocked_categories:updated.blocked_categories,blocked_domains:updated.blocked_domains,safesearch:updated.safesearch});state.version=updated.version;notice('Đã áp dụng bộ lọc mặc định cho trẻ 6–11 tuổi.');await load();break;}case 'toggle-eye-break':{const nextEnabled=button.getAttribute('aria-checked')!=='true';const res=await api(base()+'/eye-break','PUT',{enabled:nextEnabled});state.preferences.eye_break_enabled=res.eye_break_enabled;syncSwitch(button,res.eye_break_enabled);notice(res.eye_break_enabled?'Đã bật gợi ý nghỉ mắt 20-20-20 cho con.':'Đã tắt gợi ý nghỉ mắt 20-20-20.');break;}case 'start-pause':{const res=await api(base()+'/pause','POST',{});state.preferences.pause_until=res.pause_until;notice('Đã bật chế độ tạm nghỉ 2 giờ và ghi nhật ký.');await load();break;}case 'stop-pause':{await api(base()+'/pause','DELETE');state.preferences.pause_until=0;notice('Đã kết thúc chế độ tạm nghỉ.');await load();break;}case 'print-report':window.print();break;case 'eye-break-timer':{if(eyeBreakTimer){clearInterval(eyeBreakTimer);eyeBreakTimer=null;eyeBreakLeft=0;button.textContent='Nghỉ mắt 20 giây';break;}eyeBreakLeft=20;button.textContent='Đang nghỉ mắt: 20s';eyeBreakTimer=setInterval(()=>{eyeBreakLeft-=1;const btn=$('#eye-break-btn');if(eyeBreakLeft<=0||!btn){clearInterval(eyeBreakTimer);eyeBreakTimer=null;eyeBreakLeft=0;if(btn)btn.textContent='Xong rồi! Nghỉ mắt lại';return;}btn.textContent=`Đang nghỉ mắt: ${eyeBreakLeft}s`;},1000);break;}case 'privacy':{const child=document.body.dataset.child;location.href='/app/privacy'+(child?'?child='+encodeURIComponent(child):'');break;}case 'cancel-delete':case 'close-modal':$('#modal').close();break;case 'menu':sidebarOpen(!$('#navigation').classList.contains('open'));break;case 'close-menu':sidebarOpen(false);break;case 'logout':await api('auth/logout','POST',{});sessionStorage.removeItem('ks-csrf');location.href='/login';break;case 'refresh':await load();break;case 'add-child':modal('Thêm hồ sơ của con','<form id="new-child"><label>Tên gọi của con<input name="name" required maxlength="80" autocomplete="off"></label><button class="primary">Thêm hồ sơ</button></form>');break;case 'enroll':modal('Ghép máy của con','<form id="enroll-form"><p>Agent hiển thị biểu tượng và áp dụng lịch, hạn mức, danh sách chặn. Trẻ được biết và xem dữ liệu liên quan.</p><label class="check"><input type="checkbox" name="consent" required>Tôi là phụ huynh và đồng ý ghép thiết bị này.</label><button class="primary">Tạo mã 10 phút</button></form>');break;case 'pairing-profile':await downloadPairingProfile(button);break;case 'child-account':childAccountDialog();break;case 'allocation':modal('Đổi phần chia offline',`<form id="allocation-form"><label>Máy<select name="device">${deviceOptions()}</select></label><label>Ngày thường · phút<input name="weekday" type="number" min="0" max="1440" required></label><label>Cuối tuần · phút<input name="weekend" type="number" min="0" max="1440" required></label><p class="caption">Phần giảm cần xác nhận của máy và có hiệu lực từ ngày tiếp theo.</p><button class="primary">Gửi thay đổi</button></form>`);break;case 'schedule-all':case 'schedule-none':{
        const allowed=button.dataset.action==='schedule-all';
        state.scheduleDraft.forEach(row=>row.fill(allowed));
        document.querySelectorAll('#schedule button').forEach(slot=>slot.setAttribute('aria-pressed',String(allowed)));
        validateTimeSettings();
        break;
      }case 'save-schedule':{
        button.disabled=true;
        await saveTimeSettings({schedule:state.scheduleDraft.map(row=>[...row])});
        break;
      }case 'delete-child':confirmDeletion();break;case 'child-request':showChildRequest();break;}}catch(error){notice(error.message,true);}finally{button.disabled=false;}});
  document.addEventListener('paste',event=>{
    const input=event.target;
    if(input.id!=='web-domain'||input.readOnly||!event.clipboardData)return;
    event.preventDefault();
    input.value=event.clipboardData.getData('text/plain');
    normalizeWebInput(input);
  });
  document.addEventListener('input',event=>{
    if(event.target.form?.id==='quota-form')validateTimeSettings();
    if(event.target.id==='web-domain')domainError(event.target);
    if(event.target.id==='quick-add-minutes')syncAddTimePreset(event.target.value);
    if(event.target.id==='web-catalog-search'||event.target.id==='web-catalog-cat')refreshWebCatalog();
  });
  let catalogSearchTimer = null;
  function refreshWebCatalog() {
    clearTimeout(catalogSearchTimer);
    catalogSearchTimer = setTimeout(async () => {
      const q = $('#web-catalog-search')?.value || '';
      const category = $('#web-catalog-cat')?.value || '';
      try {
        const res = await api(`web/catalog?q=${encodeURIComponent(q)}&category=${encodeURIComponent(category)}&limit=60`);
        if ($('#web-catalog-list')) $('#web-catalog-list').innerHTML = webCatalogRows(res.items || []);
      } catch {}
    }, 150);
  }
  document.addEventListener('change',event=>{
    const input=event.target, form=input.form;
    if(input.matches('[data-decision-preset]')&&input.value){
      const reasonInput=input.closest('.row')?.querySelector('[data-decision-reason]');
      if(reasonInput)reasonInput.value=input.value;
    }
    if(input.id==='web-domain'&&!input.readOnly)normalizeWebInput(input);
    if(form?.dataset.groupForm){
      if(input.name==='mode'){
        form.elements.quota.disabled=input.value!=='custom';
        form.querySelector('[data-custom-limit]').hidden=form.elements.quota.disabled;
        form.querySelector('[data-entertainment-help]').hidden=input.value!=='entertainment';
      }
      if(input.name==='window')form.querySelector('.group-window').hidden=input.value!=='own';
      if(input.name==='observed_app'){
        if(input.value!==''){
          const picked=(state.observedApps||[]).find(app=>observedAppKey(app)===input.value);
          if(picked){
            form.elements.app_name.value=picked.name;
            form.elements.app_hash.value=picked.sha256;
            groupStatus(form,'Đã điền từ máy con. Bấm Thêm vào nhóm để tiếp tục.');
          }
        }
      }
      if(input.name==='exe_file')hashGroupApp(input);
    }
    if(input.id==='web-catalog-cat')refreshWebCatalog();
    if(input.id==='quick-add-target')syncAddTimePreset($('#quick-add-minutes').value);
    if(event.target.id==='quick-device')quickTargetStatus();if(event.target.id==='child-select'&&event.target.value)location.href='/app/'+document.body.dataset.view+'?child='+encodeURIComponent(event.target.value);});
  document.addEventListener('DOMContentLoaded',load);
  document.addEventListener('htmx:beforeSwap',event=>{if(event.detail?.target===document.body)sidebarOpen(false,false);});
  document.addEventListener('htmx:afterSwap',event=>{if(event.target===document.body)syncSidebarMode();});
  document.addEventListener('htmx:afterSettle',event=>{if(event.target===document.body)load();});
})();
