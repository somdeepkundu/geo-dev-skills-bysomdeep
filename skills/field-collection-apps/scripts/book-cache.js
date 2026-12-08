/* Keep the book on the phone (IndexedDB, shared by every page of this site) and ask the
   database only for recent entries. Entries can be edited or removed only within 10 minutes
   of saving (firestore.rules), so anything older than the newest saved entry minus a safety
   margin never changes. After a fix in the Firebase console, tap "Refresh all" (refreshBooks). */
(function(){
const DB='cc-books',ST='b';
const idb=()=>new Promise((res,rej)=>{const r=indexedDB.open(DB,1);r.onupgradeneeded=()=>r.result.createObjectStore(ST);r.onsuccess=()=>res(r.result);r.onerror=()=>rej(r.error)});
const get=k=>idb().then(d=>new Promise(res=>{const q=d.transaction(ST).objectStore(ST).get(k);q.onsuccess=()=>res(q.result||null);q.onerror=()=>res(null)})).catch(()=>null);
const put=(k,v)=>idb().then(d=>new Promise(res=>{const t=d.transaction(ST,'readwrite');t.objectStore(ST).put(v,k);t.oncomplete=res;t.onerror=res})).catch(()=>{});
window.refreshBooks=()=>idb().then(d=>new Promise(res=>{const t=d.transaction(ST,'readwrite');t.objectStore(ST).clear();t.oncomplete=res;t.onerror=res})).catch(()=>{}).then(()=>location.reload());
window.liveBook=async function(fs,col,key,onChange){
  const MARGIN=20*60*1000;
  let c=await get(key),timer=null;
  const save=()=>{clearTimeout(timer);timer=setTimeout(()=>put(key,c),400)};
  const emit=()=>onChange(Object.entries(c.docs).map(([id,d])=>({id,...d})).sort((a,b)=>(b.ts||0)-(a.ts||0)));
  if(!c||!c.docs){c={docs:{}}}else emit();
  let max=0;for(const d of Object.values(c.docs))if(d.ts>max)max=d.ts;
  const W=max?max-MARGIN:0;   // empty phone: listen to everything once
  return fs.onSnapshot(W?fs.query(col,fs.where('ts','>=',W)):col,snap=>{
    for(const [id,d] of Object.entries(c.docs))if((d.ts||0)>=W)delete c.docs[id];
    snap.docs.forEach(x=>{c.docs[x.id]=x.data()});save();emit()});
};
})();
