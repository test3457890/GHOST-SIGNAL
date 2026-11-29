"use strict";
let data, view="overview";
const $=id=>document.getElementById(id);
const root=document.documentElement;
function setMode(mode){if(!["essential","professional","technical"].includes(mode))return;root.dataset.mode=mode;root.dataset.inspector="visible";$("mode-select").value=mode;}
function setTheme(theme){if(!["graphite","paper"].includes(theme))return;root.dataset.theme=theme;$("theme-select").value=theme;}
$("mode-select").addEventListener("change",e=>setMode(e.target.value));
$("theme-select").addEventListener("change",e=>setTheme(e.target.value));
document.querySelectorAll("[data-set-mode]").forEach(b=>b.addEventListener("click",()=>setMode(b.dataset.setMode)));
document.querySelectorAll("[data-open]").forEach(b=>b.addEventListener("click",()=>document.querySelector('nav button[data-view="'+b.dataset.open+'"]').click()));
$("toggle-inspector").addEventListener("click",()=>{if(root.dataset.mode!=="professional")setMode("professional");else root.dataset.inspector=root.dataset.inspector==="hidden"?"visible":"hidden";});
$("about").addEventListener("click",()=>{document.querySelector('nav button[data-view="overview"]').click();$("connection").textContent="Ghost Signal 0.2.0 / fictional offline aviation laboratory";});
document.addEventListener("click",e=>{document.querySelectorAll(".menu[open]").forEach(m=>{if(!m.contains(e.target)||e.target.closest(".menu-popup"))m.open=false;});});
document.addEventListener("keydown",e=>{if(e.key==="Escape")document.querySelectorAll(".menu[open]").forEach(m=>{m.open=false;m.querySelector("summary").focus();});});

const el=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
function add(parent,tag,text,cls){const n=el(tag,text,cls);parent.append(n);return n;}
function table(parent,heads,rows){const w=add(parent,"div",undefined,"tablewrap"),t=add(w,"table"),h=add(t,"thead"),hr=add(h,"tr");heads.forEach(x=>add(hr,"th",x));const b=add(t,"tbody");rows.forEach(row=>{const r=add(b,"tr");row.forEach(x=>{const c=add(r,"td");if(x instanceof Node)c.append(x);else c.textContent=x;});});}
function link(name,label="Download"){const a=el("a",label,"download");a.href="/evidence/"+name;a.download=name;return a;}
function title(m,section,heading,intro){add(m,"div",section,"eyebrow");add(m,"h1",heading);add(m,"p",intro,"intro");}
function scores(){const score=data.challenges.filter(c=>data.solved.includes(c.id)).reduce((a,c)=>a+c.points,0);$("score").textContent=score+" / "+data.challenges.reduce((a,c)=>a+c.points,0)+" pts";$("progress").value=score;$("solved").textContent=data.solved.length+" of "+data.challenges.length+" completed";}
function render(){
 const m=$("workspace");m.replaceChildren();document.querySelectorAll("nav button[data-view]").forEach(b=>{if(b.dataset.view===view)b.setAttribute("aria-current","page");else b.removeAttribute("aria-current");});if(data.challenges.length)scores();
 if(view==="overview"){
  title(m,"GS-047 / Briefing","Experimental telemetry incident","A ground monitoring station has retained an encrypted research-aircraft frame after an integrity warning. Examine the recovered encoder, reconstruct the message and identify the related maintenance change.");
  add(m,"div","Exercise boundary: simulated aircraft and communications only. No RF receiver, live flight feed or operational avionics connection.","notice");
  add(m,"h2","Investigation sequence");table(m,["ID","Objective","Points","State"],data.challenges.map(c=>[c.id,c.title,c.points,data.solved.includes(c.id)?"COMPLETE":"OPEN"]));
  add(m,"h2","Evidence intake");table(m,["Record","Status","Action"],[["Intercepted frame","Retained",link("frame.hex")],["Recovered firmware","Retained",link("telemetry_cipher.c")],["Evidence manifest","Generated",link("manifest.json")]]);
 }else if(view==="signals"){
  title(m,"GS-047 / Signal analysis","Intercepted flight frame","The receiver retained this synthetic payload in hexadecimal. Download the original evidence for analysis in your own tools.");
  const pre=add(m,"pre",undefined,"hex"),pairs=data.frame.match(/../g)||[];pre.textContent=Array.from({length:Math.ceil(pairs.length/16)},(_,i)=>(i*16).toString(16).padStart(4,"0")+"  "+pairs.slice(i*16,i*16+16).join(" ")).join("\n");
  table(m,["Artifact","Format","Action"],[["Station header","Hexadecimal ASCII",link("station.hex")],["Flight frame","Hexadecimal bytes",link("frame.hex")],["Protocol notes","Plain text",link("protocol.txt")],["Recovered encoder","C source",link("telemetry_cipher.c")]]);
 }else if(view==="track"){
  title(m,"GS-047 / Flight track","Ground receiver track","Synthetic local Cartesian coordinates in nautical miles. This chart is an exercise record, not a geographic or navigational map.");
  const ns="http://www.w3.org/2000/svg",svg=document.createElementNS(ns,"svg");svg.setAttribute("viewBox","0 0 620 280");svg.setAttribute("role","img");svg.setAttribute("aria-label","Synthetic flight track, east and north in nautical miles");svg.classList.add("track");m.append(svg);
  function s(tag,attrs,txt){const a=document.createElementNS(ns,tag);Object.entries(attrs).forEach(([k,v])=>a.setAttribute(k,v));if(txt)a.textContent=txt;svg.append(a);}
  for(let x=0;x<=10;x+=2){s("line",{x1:55+x*50,y1:18,x2:55+x*50,y2:238,stroke:"#b4c0c1"});s("text",{x:55+x*50,y:254,"text-anchor":"middle","font-size":11},String(x));}
  for(let y=0;y<=6;y+=2){s("line",{x1:55,y1:238-y*34,x2:555,y2:238-y*34,stroke:"#b4c0c1"});s("text",{x:40,y:242-y*34,"text-anchor":"end","font-size":11},String(y));}
  s("polyline",{points:data.track.map(r=>[55+Number(r[2])*50,238-Number(r[3])*34].join(",")).join(" "),fill:"none",stroke:"#34434e","stroke-width":3});
  data.track.forEach(r=>s("circle",{cx:55+Number(r[2])*50,cy:238-Number(r[3])*34,r:4,fill:"#34434e"}));
  s("text",{x:300,y:274,"text-anchor":"middle","font-size":12},"East (NM)");s("text",{x:12,y:12,"font-size":11},"North (NM)");
  add(m,"h2","Track records");table(m,["UTC","Aircraft","East NM","North NM","Altitude ft","Heading °","Speed kt"],data.track);m.append(link("track.csv","Download track CSV"));
 }else if(view==="evidence"){
  title(m,"GS-047 / Evidence","Evidence inventory","Original generated artifacts and their SHA-256 fingerprints. Verify each downloaded file against the manifest before analysis.");
  table(m,["File","Bytes","SHA-256","Action"],data.manifest.map(f=>[f.name,f.size,el("span",f.sha256,"hash mono"),link(f.name)]));m.append(link("manifest.json","Download manifest JSON"));
 }else if(view==="recorder"){
  title(m,"GS-047 / Recorders","Recorder and radio evidence","Inspect the fictional binary recorder, offline packet capture and synthetic tone recording. No live radio interfaces.");
  table(m,["Artifact","Format","Action"],[["Packet capture","PCAP USER0",link("capture.pcap")],["Packet format","Text",link("capture-format.txt")],["Flight recorder","GSR1 binary",link("recorder.bin")],["Recorder layout","Text",link("recorder-format.txt")],["Radio recording","PCM WAV",link("radio.wav")],["Tone mapping","Text",link("radio-format.txt")]]);
 }else if(view==="report"){
  title(m,"GS-047 / Report","Investigation report","Document evidence, methodology, findings and limitations. Export locally; notes are not sent to the server.");
  const fields=["Evidence and hashes","Method","Findings","Limitations and remediation"];
  const inputs=fields.map((f,i)=>{const label=add(m,"label",f);const t=add(m,"textarea");t.id="report-"+i;label.htmlFor=t.id;t.rows=4;t.className="report-field";return t;});
  const b=add(m,"button","Export report");b.addEventListener("click",()=>{const txt=["GHOST SIGNAL / "+data.team,"Synthetic investigation",...fields.map((f,i)=>f+"\n"+inputs[i].value)].join("\n\n");const url=URL.createObjectURL(new Blob([txt],{type:"text/plain"}));const a=el("a");a.href=url;a.download="investigation-report.txt";a.click();URL.revokeObjectURL(url);});
 }else if(view==="admin"){
  title(m,"ORGANIZER / EVENT STATUS","Organizer console","Event mode only. Enter your private organizer credential to inspect team progress. Solutions remain in private organizer files.");
  const label=add(m,"label","Organizer token"),input=add(m,"input");input.id="admin-token";label.htmlFor=input.id;input.type="password";input.autocomplete="off";const b=add(m,"button","Load standings");const area=add(m,"div");
  b.addEventListener("click",async()=>{area.replaceChildren();try{const r=await fetch("/api/admin",{headers:{"Authorization":"Bearer "+input.value}});input.value="";if(!r.ok)throw Error();const j=await r.json();table(area,["Team","Solved","Points"],j.teams.map(t=>[t.name,t.solved,t.score]));}catch{add(area,"p","Organizer access unavailable or denied.");}});
 }else{
  title(m,"GS-047 / Challenges","Submit investigation findings","Submit the requested value for each stage. Answers are checked by the local server. Event mode separates team cases and scores; practice mode is shared locally.");
  data.challenges.forEach(c=>{
   const sec=add(m,"section",undefined,"challenge");add(sec,"h2",c.id+" / "+c.title+" · "+c.points+" pts");add(sec,"div",data.solved.includes(c.id)?"COMPLETE":"OPEN","status");add(sec,"p",c.prompt);
   const d=add(sec,"details");add(d,"summary","Investigation hint");add(d,"p",c.hint);
   const form=add(sec,"form"),label=add(form,"label","Answer"),input=add(form,"input");input.id="answer-"+c.id;label.htmlFor=input.id;input.maxLength=128;input.required=true;input.autocomplete="off";const b=add(form,"button","Submit");b.type="submit";const output=add(form,"output");output.setAttribute("role","status");
   form.addEventListener("submit",async e=>{e.preventDefault();b.disabled=true;try{const r=await fetch("/api/submit",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id:c.id,answer:input.value})});if(!r.ok)throw Error("Submission failed");const j=await r.json();data.solved=j.solved;scores();sec.querySelector(".status").textContent=data.solved.includes(c.id)?"COMPLETE":"OPEN";output.textContent=j.accepted?"Accepted":"Not accepted";if(j.accepted)input.value="";}catch{output.textContent="Unable to submit; check local server.";}finally{b.disabled=false;}});
  });
 }
}
async function load(){try{const r=await fetch("/api/case");if(r.status===401){data=null;const m=$("workspace");m.replaceChildren();title(m,"EVENT / ACCESS","Team sign-in","Use the individual credential supplied by the organizer.");const label=add(m,"label","Team token"),input=add(m,"input");input.id="team-token";label.htmlFor=input.id;input.type="password";input.autocomplete="off";const b=add(m,"button","Sign in");const status=add(m,"p");b.addEventListener("click",async()=>{try{const a=await fetch("/api/login",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({token:input.value})});input.value="";if(!a.ok)throw Error();view="overview";await load();}catch{status.textContent="Sign-in denied.";}});$("connection").textContent="Team sign-in required";$("signout").hidden=true;$("events").replaceChildren();$("score").textContent="Not signed in";$("progress").value=0;$("solved").textContent="";return;}if(!r.ok)throw Error();data=await r.json();$("signout").hidden=!data.event;$("events").replaceChildren();data.events.forEach(row=>{const tr=add($("events"),"tr");row.forEach(v=>add(tr,"td",v));});$("connection").textContent="Case available";render();}catch{$("connection").textContent="Case unavailable";$("workspace").replaceChildren(el("h1","Unable to load case"));}}
document.querySelectorAll("nav button[data-view]").forEach(b=>b.addEventListener("click",()=>{if(!data&&b.dataset.view==="admin"){data={challenges:[],solved:[],team:"Organizer"};view="admin";render();data=null;return;}if(!data)return;view=b.dataset.view;render();$("workspace").focus();}));$("refresh").addEventListener("click",load);$("signout").addEventListener("click",async()=>{await fetch("/api/logout",{method:"POST",headers:{"Content-Type":"application/json"},body:"{}"});view="overview";await load();});load();
