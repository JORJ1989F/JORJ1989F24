# Builds Acceptable Losses Beta from the original page. Every change is an exact, checked replacement, so the rules cannot drift.
import re,shutil,os,json,sys
B='/home/claude/'; SRC=B+'jorj1989f05/games/acceptable-losses/'; OUT=B+'jorj1989f24/games/acceptable-losses-beta/'
s=open(SRC+'index.html',encoding='utf-8').read(); mean=json.load(open(B+'_al/out/mean.json')); rmeta=json.load(open(B+'_al/out/rocks.json'))
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} got {c}: {a[:110]!r}')
    s=s.replace(a,b)
def cut(a,b,new,keep_b=True):
    global s
    i=s.index(a); j=s.index(b,i+len(a)); s=s[:i]+new+s[(j if keep_b else j+len(b)):]
# ---------------------------------------------------------------- page
R('<script src="../shared/gamekit.js" data-game="acceptable-losses" data-esc="1"></script>','<script src="../shared/gamekit.js" data-game="acceptable-losses-beta"></script>')
R('<script src="../shared/pop.js"></script>','<script src="../shared/pop.js" data-pop=\'{"line":1.3,"rim":1.1,"sat":0.12,"lift":0.12,"back":0.1,"calm":0.1,"vivid":1.04}\'></script>')
R('<title>Acceptable Losses</title>','<title>Acceptable Losses Beta</title>\n<link rel="icon" href="art/icon.png">\n<link rel="apple-touch-icon" href="art/icon.png">\n<meta name="apple-mobile-web-app-title" content="Losses Beta">')
s=re.sub(r'<script src="\.\./shared/truelight\.js"[^\n]*\n','',s); s=re.sub(r'<link rel="preload"[^\n]*(truelight|detail\.jpg)[^\n]*\n','',s)
R("localStorage.getItem('al.'+k)","localStorage.getItem('alb.'+k)"); R("localStorage.setItem('al.'+k,v)","localStorage.setItem('alb.'+k,v)"); R("localStorage.removeItem('al.'+k)","localStorage.removeItem('alb.'+k)")
# ---------------------------------------------------------------- quality
cut("const QUAL={low:","const store=","""const QUAL={low:{tex:512,gt:512,sh:1024,px:.8,cap:1.25,post:0,grass:1500,peb:0,paint:1024,aa:0},med:{tex:512,gt:1024,sh:2048,px:1.25,cap:1.5,post:1,grass:6000,peb:900,paint:2048,aa:2},
  high:{tex:1024,gt:1024,sh:4096,px:2,cap:2,post:1,grass:14000,peb:2200,paint:2048,aa:4},ultra:{tex:1536,gt:2048,sh:4096,px:9,cap:9,post:2,grass:26000,peb:4500,paint:4096,aa:4}};
""")
# ---------------------------------------------------------------- photographed surfaces
GT='''/* ================= photographed surfaces =================
   Real ground, rock, paint and rust (CC0, see LICENSES.txt), fetched when a map needs them. PH holds the mean colour of each. */
const PH=%s;
const texQ=new Map(),texL=new THREE.TextureLoader(),blankT=(r,g,b)=>{const t=new THREE.DataTexture(new Uint8Array([r,g,b,255]),1,1);t.needsUpdate=true;return t};
const getTex=f=>{let p=texQ.get(f);if(!p){const go=n=>texL.loadAsync('./tex/'+f).catch(e=>n?new Promise(r=>setTimeout(r,500)).then(()=>go(n-1)):null);p=go(2).then(t=>{if(!t){console.warn('A surface did not load, using a plain one: '+f);t=/_n/.test(f)?blankT(128,128,128):blankT(128,124,116)}t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=2;texT[f]=t;return t});texQ.set(f,p)}return p},texT={};
/* what each climate is made of: sand, cracked earth, gravel, scrub, paving, rock face, snow */
const PAL={desert:['sand','crackle','gravel','drygrass','pave','strata'],red:['clay','cracked','gravel','drygrass','pave','tiger'],swamp:['mud','soil','grit','turf','pave','greyrock'],snow:['soil','ice','grit','drygrass','pave','greyrock'],city:['ash','asphalt','grit','drygrass','pave','greyrock'],
  dusk:['dune','crackle','gravel','drygrass','pave','cliff'],lava:['cinder','crust','gravel','soil','pave','darkrock'],coast:['dune','sand','grit','drygrass','pave','marble'],night:['sand','cracked','gravel','drygrass','pave','cliff'],plaza:['marble','pave','grit','drygrass','pave','marble'],
  moon:['ash','grit','gravel','ash','pave','greyrock'],mars:['dune','cracked','gravel','clay','pave','tiger'],marsice:['clay','cracked','gravel','clay','pave','cliff'],europa:['snow','ice','marble','snow','pave','marble'],enceladus:['snow','ice','marble','snow','pave','greyrock'],titan:['sand','cracked','gravel','clay','pave','tiger'],ganymede:['ash','ice','gravel','ash','pave','greyrock']};
/* the colour each slot should average out to, so every climate keeps the palette it was given */
const SLOT=[[.52,.405,.28,.93],[.47,.385,.285,.92],[.43,.37,.30,.9],[.33,.30,.17,.96],[.38,.365,.33,.86],[.44,.31,.22,.87],[.80,.86,.94,.55]];
const HULLP=['h_paint','h_conc','h_corr','h_steel','h_rust','','h_paint','h_rust','sand','crackle','strata','gravel','drygrass','pave','','h_bark'];
const palOf=id=>[...(PAL[MAPS[id].bio]||PAL.desert),'snow'],pairOf=n=>[n+'_c.webp',n+'_n.webp'];
const needTex=id=>Promise.all([...new Set(palOf(id))].flatMap(pairOf).map(getTex));
const needHull=()=>Promise.all([...new Set(HULLP.filter(Boolean))].flatMap(pairOf).map(getTex));
let gtA,gtB,gtFor='',rockM=null;const V3=a=>new THREE.Vector3(...a);
const groundMat=new THREE.ShaderMaterial({uniforms:{uOut:{value:0},uC:{value:null},uN:{value:null},uM:{value:V3([1,1,1])},uTo:{value:V3([1,1,1])},uR:{value:.9},uKeep:{value:.6},uTx:{value:1/1024}},vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',depthTest:false,depthWrite:false,
  fragmentShader:`precision highp float;varying vec2 vUv;uniform float uOut,uR,uKeep,uTx;uniform sampler2D uC,uN;uniform vec3 uM,uTo;
  void main(){vec4 n=texture2D(uN,vUv);if(uOut>.5){float a=0.;for(int i=0;i<8;i++){float t=float(i)*.785;a+=clamp(texture2D(uN,vUv+vec2(cos(t),sin(t))*uTx*7.).b-n.b,0.,1.);}gl_FragColor=vec4(n.rg,n.b,clamp(1.-a*.30,0.,1.)*mix(.72,1.,smoothstep(0.,.35,n.b)));return;}
   vec3 c=pow(texture2D(uC,vUv).rgb,vec3(2.2));float lm=dot(uM,vec3(.33)),lt=dot(uTo,vec3(.33));vec3 k=mix(uTo/max(uM,vec3(.004)),vec3(lt/lm),uKeep);c=c*k;float l=dot(c,vec3(.33));c=mix(c,c*(lt/max(l,.02)),.10);
   gl_FragColor=vec4(sqrt(clamp(c,0.,1.)),clamp(uR-(n.b-.5)*.12,.04,1.));}`});
/* fills the ground arrays for one climate, and re-cuts the boulders from the same rock */
function makeGroundSurf(id){const z=Q.gt,key=MAPS[id].bio+z;if(gtFor===key)return;gtFor=key;if(!gtA||gtA.width!==z){gtA?.dispose();gtB?.dispose();const o={minFilter:THREE.LinearMipmapLinearFilter,magFilter:THREE.LinearFilter,wrapS:THREE.RepeatWrapping,wrapT:THREE.RepeatWrapping,depthBuffer:false,generateMipmaps:false,anisotropy:min(8,maxAniso)};gtA=new THREE.WebGLArrayRenderTarget(z,z,7,o);gtB=new THREE.WebGLArrayRenderTarget(z,z,7,o);G.uGA.value=gtA.texture;G.uGB.value=gtB.texture}
  const u=groundMat.uniforms;gtA.texture.generateMipmaps=gtB.texture.generateMipmaps=false;palOf(id).forEach((n,l)=>{u.uC.value=texT[n+'_c.webp'];u.uN.value=texT[n+'_n.webp'];u.uM.value.set(...PH[n]);const t=SLOT[l];u.uTo.value.set(t[0],t[1],t[2]);u.uR.value=n==='ice'?.34:n==='mud'?.62:t[3];u.uKeep.value=l===3?.25:l===6?.2:.42;u.uTx.value=1/z;if(l===6)gtA.texture.generateMipmaps=gtB.texture.generateMipmaps=true;u.uOut.value=0;fsq(groundMat,gtA,l);u.uOut.value=1;fsq(groundMat,gtB,l)});
  if(rockM){const n=palOf(id)[5];rockM.uniforms.uPh.value=texT[n+'_c.webp'];rockM.uniforms.uPhN.value=texT[n+'_n.webp'];rockM.uniforms.uPhM.value.set(...PH[n]);rockM.uniforms.uOut.value=0;fsq(rockM,rtA,L.rock);rockM.uniforms.uOut.value=1;fsq(rockM,rtB,L.rock)}
  for(const f of new Set(palOf(id).flatMap(pairOf)))texT[f].dispose()}

/* ================= procedural PBR surfaces =================''' % json.dumps(mean,separators=(',',':'))
R("/* ================= procedural PBR surfaces =================",GT)
R("pave:13,sign:14}, LAYERS=15;","pave:13,sign:14,bark:15}, LAYERS=16;")
R("uniform sampler2D uSign; /* spZ","uniform sampler2D uSign,uPh,uPhN;uniform vec3 uPhM;uniform float uHas; /* spZ")
# cleaner factory paint: chips gather at seams, streaks are lighter
R("s.a=vec3(tone)*(1.-.32*streak)*(.82+.3*n2); s.a=mix(s.a,s.a*vec3(.62,.44,.3),streak*.55);","s.a=vec3(tone)*(1.-.16*streak); s.a=mix(s.a,s.a*vec3(.66,.5,.36),streak*.35);")
R("float wear=smoothstep(.62,.78,n2+.25*(1.-smoothstep(0.,.12,p.x))+.12*n3);","float wear=smoothstep(.74,.86,n2+.24*(1.-smoothstep(0.,.10,p.x))+.10*n3);")
cut("void main(){ if(l==14){vec4 t=texture2D(uSign,vUv);","const SIGNS=","""void main(){ if(l==14){vec4 t=texture2D(uSign,vUv);gl_FragColor=uOut<.5?vec4(t.rgb,.55):vec4(.5,.5,1.,0.);return;}
 float e=1./1024.,hx=0.,hy=0.;S s;for(int k=0;k<3+spZ;k++){if(k>0&&uOut<.5)break;S q=surf(vUv+(k==1?vec2(e,0.):k==2?vec2(0.,e):vec2(0.)));if(k==0)s=q;else if(k==1)hx=q.h;else hy=q.h;}
 vec4 pn=vec4(.5,.5,.5,1.);float pk=0.;
 if(uHas>.5){float rp=l==0||l==6?1.:l==3?2.:1.;vec2 pu=vUv*rp;vec3 ph=pow(texture2D(uPh,pu).rgb,vec3(2.2)),rel=clamp(ph/max(uPhM,vec3(.004)),0.,3.2);pn=texture2D(uPhN,pu);float lu=dot(rel,vec3(.33));
  if(l==0||l==6){float chip=smoothstep(.0,.10,ph.r-ph.g*.92)*smoothstep(1.1,1.9,lu);s.a*=mix(1.,lu,.62);s.a=mix(s.a,vec3(.34,.17,.085)*(.6+.5*lu),chip*.9);s.r=mix(s.r,.82,chip)-(lu-1.)*.10;s.m*=1.-chip;pk=.9;}
  else if(l==1){s.a=s.a*.35+vec3(.60,.57,.52)*rel*.62*s.o;s.r=.9-(pn.b-.5)*.1;pk=1.;}
  else if(l==2){s.a=mix(s.a,vec3(.60,.59,.57)*rel*(.72+.28*s.o),.72);float ru=smoothstep(1.12,1.5,rel.r/max(rel.b,.05));s.r=mix(.46,.9,ru);s.m*=1.-ru;pk=.5;}
  else if(l==3){s.a*=mix(vec3(1.),rel,.7);pk=.6;}
  else if(l==4){s.a*=mix(vec3(1.),rel*vec3(1.05,.95,.88),.7);pk=.6;}
  else if(l==7){float bare=smoothstep(.02,-.03,ph.r-ph.b*1.05);s.a=ph*vec3(3.1,2.9,2.8);s.a=mix(s.a,vec3(dot(s.a,vec3(.33))),.35);s.m=bare*.7;s.r=mix(.9,.5,bare);s.o=.75+.25*pn.b;s.h=pn.b*.2;pk=1.1;}
  else if(l==15){s.a=vec3(.62,.56,.50)*rel;s.r=.95;s.h=0.;s.o=.5+.5*pn.b;pk=1.5;}
  else{vec3 to=l==8?vec3(.52,.405,.28):l==9?vec3(.47,.385,.285):l==10?vec3(.46,.33,.235):l==11?vec3(.43,.37,.30):l==12?vec3(.33,.30,.17):vec3(.42,.40,.36);vec3 nt=mix(rel*to,ph*dot(to,vec3(.33))/max(dot(uPhM,vec3(.33)),.004),.4);s.a=l==13?nt*(.35+.65*s.o):nt;s.h=l==13?s.h*.5:0.;if(l!=13){hx=0.;hy=0.;}else{hx*=.5;hy*=.5;}s.r=.9-(pn.b-.5)*.1;s.m=0.;s.o=l==13?s.o:.55+.45*smoothstep(0.,.5,pn.b);pk=1.25;}}
 if(uOut<.5){gl_FragColor=vec4(sqrt(clamp(s.a,0.,1.)),clamp(s.r,.04,1.));return;}
 if(l==7||l==15){hx=s.h;hy=s.h;}
 float k=l==10?7.:l>=8?4.5:3.2;vec2 n=vec2(s.h-hx,s.h-hy)*k+(pn.xy*2.-1.)*pk;n/=sqrt(1.+dot(n,n));gl_FragColor=vec4(n*.5+.5,clamp(s.o,0.,1.),clamp(s.m,0.,1.));}`;
""")
R("uSnow:{value:0},uGray:{value:0},uBare","uGA:{value:null},uGB:{value:null},uHt:{value:null},uCl:{value:0},uWet:{value:0},uSnow:{value:0},uGray:{value:0},uBare")
R("uniforms:{uOut:{value:0},uSign:{value:sg}}","uniforms:{uOut:{value:0},uSign:{value:sg},uHas:{value:HULLP[l]?1:0},uPh:{value:texT[HULLP[l]+'_c.webp']||null},uPhN:{value:texT[HULLP[l]+'_n.webp']||null},uPhM:{value:V3(PH[HULLP[l]]||[1,1,1])}}")
R("G.uAlb.value=rtA.texture;G.uNrm.value=rtB.texture;paint.forEach(m=>m.dispose());sg.dispose()}","G.uAlb.value=rtA.texture;G.uNrm.value=rtB.texture;rockM?.dispose();rockM=paint[L.rock];paint.forEach(m=>m!==rockM&&m.dispose());sg.dispose();for(const n of new Set(HULLP))if(n&&texT[n+'_c.webp'])for(const f of pairOf(n))texT[f].dispose();gtFor=''}")
# ---------------------------------------------------------------- shared shader pieces
R("float o=.0062;vec2 f=","cu+=vec2(sin(w.z*.55+w.x*.21),sin(w.x*.49-w.z*.27))*.0022;float o=.0062;vec2 f=")
R("mix(mix(.17,.50,f.g),1.,f.r)","mix(mix(.19,.52,f.g),1.,f.r)")
R("""float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}`;""","""float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}`;
/* slow cloud shadows, and air that glows toward the sun */
const glslAir=`uniform float uCl;uniform vec3 uSun,uGl;float cloudS(vec3 w){vec2 q=w.xz*.011+vec2(uT*.010,uT*.006);float c=ns(q)*.6+ns(q*2.3+4.)*.28+ns(q*5.1)*.12;return 1.-uCl*smoothstep(.46,.68,c);}`;
const airFog=`#ifdef USE_FOG
float fogFactor=smoothstep(fogNear,fogFar,vFogDepth);vec3 vd=normalize(vWp-cameraPosition);float sg=pow(max(dot(vd,uSun),0.),5.);vec3 fcl=mix(fogColor,uGl*dot(fogColor,vec3(.5)),sg*.6);float low=exp(-max(vWp.y+.5,0.)*.22)*smoothstep(fogNear*.25,fogFar*.9,vFogDepth)*.35;fogFactor=max(fogFactor,low);gl_FragColor.rgb=mix(gl_FragColor.rgb,fcl,fogFactor);
#endif`;""")
for m in ("uGray:preview?fw:G.uGray}","uLineC:G.uLineC,uLem:G.uLem}","uPaint:G.uPaint});s.vertexShader"):
    pass
R("uSnow:preview?fw:G.uSnow,uGray:preview?fw:G.uGray}","uSnow:preview?fw:G.uSnow,uGray:preview?fw:G.uGray,uCl:preview?fw:G.uCl,uSun:G.uSun,uGl:G.uGl}")
R("varying vec4 vM,vFx;varying vec2 vU;${glslFog}${glslTBN}vec4 tA,tB;float sootG;","varying vec4 vM,vFx;varying vec2 vU;${glslFog}${glslTBN}${glslAir}vec4 tA,tB;float sootG;")
R("tA=texture(uAlb,vec3(vU,ly));tB=texture(uNrm,vec3(vU,ly));","tA=texture(uAlb,vec3(vU,ly));tA.rgb*=tA.rgb;tB=texture(uNrm,vec3(vU,ly));if(ly==0.||ly==2.){vec3 t2=texture(uAlb,vec3(vU*.37+.31,ly)).rgb;tA.rgb*=mix(1.,clamp(dot(t2,t2)*.62+.42,.6,1.35),.5);}")
R("float dn=ns(vWp.xz*1.7)*.6+ns(vWp.xz*7.)*.4;float dust=smoothstep(.35,1.,up)*smoothstep(.35,.75,dn)*.5+smoothstep(1.1,0.,vObj.y)*.35*dn;","float dn=ns(vObj.xz*1.7+vObj.y)*.6+ns(vObj.xz*7.)*.4;float dust=smoothstep(.35,1.,up)*smoothstep(.45,.85,dn)*.34*(1.-vM.y*.45)+smoothstep(.85,0.,vObj.y)*.55*(.4+.6*dn);")
R("reflectedLight.directDiffuse*=mix(1.,ao,.5);reflectedLight.indirectDiffuse*=ao;reflectedLight.indirectSpecular*=ao;')\n    .replace('#include <opaque_fragment>','outgoingLight=fow(outgoingLight,vWp);\\n#include <opaque_fragment>')","float cs=cloudS(vWp);reflectedLight.directDiffuse*=mix(1.,ao,.5)*cs;reflectedLight.directSpecular*=cs;reflectedLight.indirectDiffuse*=ao;reflectedLight.indirectSpecular*=ao;')\n    .replace('#include <opaque_fragment>','outgoingLight=fow(outgoingLight,vWp);\\n#include <opaque_fragment>').replace('#include <fog_fragment>',airFog)")
# ---------------------------------------------------------------- ground
R("uAlb:G.uAlb,uNrm:G.uNrm,uPaint:G.uPaint,uT:G.uT,uTint","uAlb:G.uGA,uNrm:G.uGB,uPaint:G.uPaint,uCl:G.uCl,uSun:G.uSun,uGl:G.uGl,uT:G.uT,uTint")
R("varying vec3 vWp,vWn;${glslFog}${glslTBN}vec4 gA,gB;vec3 gN;","varying vec3 vWp,vWn;${glslFog}${glslTBN}${glslAir}vec4 gA,gB;vec3 gN;float gH;")
cut("void lay(float l,vec2 u,float w,","`)\n  .replace('#include <map_fragment>',`vec3 gn","""void lay(float l,vec2 u,float w,inout vec4 A,inout vec4 Bb,inout float W2){if(w<.01)return;vec4 a=texture(uAlb,vec3(u,l)),b=texture(uNrm,vec3(u,l));vec2 v=mat2(.8,-.6,.6,.8)*u*.29+.17;vec3 c=texture(uAlb,vec3(v,l)).rgb;a.rgb*=a.rgb;c*=c;a.rgb=mix(a.rgb,sqrt(a.rgb*c)*1.02,.5);
 float k=w*(.12+b.z*1.5);k=k*k*k;A+=a*k;Bb+=b*k;W2+=k;}""")
R("lay(8.,p*.115,sand*nk,A,Bb,Wt);lay(9.,p*.16+.3,crk*nk,A,Bb,Wt);lay(11.,p*.16,(grav+rock*.15)*nk,A,Bb,Wt);lay(12.,p*.17,scr*nk,A,Bb,Wt);lay(13.,p*.09,pave,A,Bb,Wt);","lay(0.,p*.155,sand*nk,A,Bb,Wt);lay(1.,p*.145+.3,crk*nk,A,Bb,Wt);lay(2.,p*.17,(grav+rock*.15)*nk,A,Bb,Wt);lay(3.,p*.19,scr*nk,A,Bb,Wt);lay(4.,p*.13,pave,A,Bb,Wt);")
s=s.replace(",10.))*bw",",5.))*bw")
R("float k=smoothstep(.25,.75,rock+(ra.g-.35)*.6);","ra.rgb*=ra.rgb;float k=smoothstep(.25,.75,rock+(rb.z-.5)*.7);")
R("col=mix(col,vec3(.80,.86,.94)*(.86+.2*a2),clamp(sn,0.,1.));","sn=clamp(sn,0.,1.);if(sn>.01){vec4 sa=texture(uAlb,vec3(p*.12,6.)),sb=texture(uNrm,vec3(p*.12,6.));sn=smoothstep(.12,.62,sn+(sb.z-Bb.z)*.35);col=mix(col,sa.rgb*sa.rgb*(.90+.16*a2),sn);Bb=mix(Bb,sb,sn*.85);A.a=mix(A.a,sa.a+.12,sn);}")
R("gB=vec4(mix(Bb.xy,vec2(.5)+(Bb.xy-.5)*.45,sn),mix(Bb.z,1.,sn*.7),Bb.w);","gH=Bb.z;gB=vec4(Bb.xy,Bb.w,Bb.w);")
R("vec3 t=normalize(vec3(q*1.35,sqrt","vec3 t=normalize(vec3(q*1.5,sqrt")
R("reflectedLight.indirectDiffuse*=ao;reflectedLight.directDiffuse*=mix(1.,ao,.45);reflectedLight.indirectSpecular*=ao;')\n  .replace('#include <opaque_fragment>','outgoingLight=fow(outgoingLight,vWp);\\n#include <opaque_fragment>')};\nmatGround","float cs=cloudS(vWp);reflectedLight.indirectDiffuse*=ao;reflectedLight.directDiffuse*=mix(1.,ao,.55)*cs;reflectedLight.directSpecular*=cs;reflectedLight.indirectSpecular*=ao;')\n  .replace('#include <opaque_fragment>','outgoingLight=fow(outgoingLight,vWp);\\n#include <opaque_fragment>').replace('#include <fog_fragment>',airFog)};\nmatGround")
# ---------------------------------------------------------------- water: depth, shore and swell
R("Object.assign(s.uniforms,{uT:G.uT,uFog:G.uFog,uFow:G.uFow,uLem:G.uLem});s.vertexShader","Object.assign(s.uniforms,{uT:G.uT,uFog:G.uFog,uFow:G.uFow,uLem:G.uLem,uHt:G.uHt,uWet:G.uWet,uCl:G.uCl,uSun:G.uSun,uGl:G.uGl});s.vertexShader")
R("uniform float uT;uniform vec3 uLem;${glslFog}${glslTBN}float wv","uniform float uT,uWet;uniform vec3 uLem;uniform sampler2D uHt;${glslFog}${glslTBN}${glslAir}float wv")
R("diffuseColor.rgb=mix(diffuseColor.rgb,iri*vec3(.32,.24,.36),film*.4);')","diffuseColor.rgb=mix(diffuseColor.rgb,iri*vec3(.32,.24,.36),film*mix(.4,.12,uWet));if(uWet>.5&&abs(vWp.y-WLV)<.02){float dp=WLV-texture2D(uHt,(vWp.xz+BRDV+.5)/HNV).r;float hot=step(1.,dot(uLem,vec3(1.)));float sh=smoothstep(.0,.9,dp+(ns(vWp.xz*1.3+uT*.15)-.5)*.12);diffuseColor.a*=mix(mix(.30,1.,sh),1.,hot);diffuseColor.rgb=mix(diffuseColor.rgb*2.2+vec3(.05,.05,.035),diffuseColor.rgb,sh);float fo=smoothstep(.20,.04,dp+(ns(vWp.xz*2.6-uT*.35)-.5)*.16)*smoothstep(-.02,.03,dp);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.62,.62,.56),fo*.5*(1.-hot));diffuseColor.a=max(diffuseColor.a,fo*.6);}'.replaceAll('WLV','(-0.55)').replaceAll('BRDV','52.').replaceAll('HNV','361.'))")
R("const matOil=new","matSludge.onBeforeRender=()=>{G.uWet.value=1};const matOil=new")
# ---------------------------------------------------------------- sky: lit clouds and ground bounce
R("uEarth:{value:1},uSpace:{value:0}}","uEarth:{value:1},uSpace:{value:0},uT:G.uT,uDust:G.uDust}")
R("uniform vec3 uSun,uHz,uZn,uGl;uniform float uSpace,uEarth;","uniform vec3 uSun,uHz,uZn,uGl,uDust;uniform float uSpace,uEarth,uT;")
R("vec2 q=v.xz/(v.y+.25)*2.2;float f=n(q)+.5*n(q*2.1+3.)+.25*n(q*4.3);c=mix(c,(uHz*.6+uGl*.45)*1.05,smoothstep(.95,1.35,f)*.55*smoothstep(.02,.25,v.y));","if(uSpace<.5){vec2 q=v.xz/(v.y+.18)*1.5+uT*vec2(.006,.003);vec2 wq=q+vec2(n(q*1.3),n(q*1.3+7.))*.7;float f=0.,g=0.,am=.5;vec2 so=uSun.xz*.16;for(int i=0;i<5;i++){f+=am*n(wq);g+=am*n(wq+so);wq=wq*2.07+3.1;am*=.5;}float de=smoothstep(.46,.74,f),lit=clamp(.55+(f-g)*3.2,0.,1.);vec3 cl=mix(uHz*.42+uZn*.22,uGl*.95+uHz*.35,lit);cl+=uGl*pow(s,10.)*(1.-de)*1.2;c=mix(c,cl,de*.85*smoothstep(.0,.20,v.y));}")
R("if(v.y<0.)c=mix(c,uHz*.4,smoothstep(0.,-.12,v.y));","if(v.y<0.)c=mix(c,uDust*(dot(uGl,vec3(.33))*max(uSun.y,.2)*1.1+dot(uHz,vec3(.33))*.4),smoothstep(0.,-.10,v.y));")
R("skyMesh=m}\nlet envRT","skyMesh=m}\nlet envRT")
R("G.uSnow.value=BM.snow;","G.uSnow.value=BM.snow;G.uCl.value=BM.space?0:({swamp:.5,city:.55,coast:.38,titan:.25,mars:.18,marsice:.22,lava:.3,night:.35}[MP.bio]??.42);")
# ---------------------------------------------------------------- load order
R("setMap(id);dropMap();makeHeights();applyBiome();makeTerrain();","setMap(id);dropMap();makeHeights();heightTex();applyBiome();makeGroundSurf(id);makeTerrain();")
R("let loadedMap=null;","""let loadedMap=null,htT=null;
function heightTex(){const h=new Uint16Array(HN*HN);for(let i=0;i<h.length;i++)h[i]=THREE.DataUtils.toHalfFloat(HGT[i]);htT?.dispose();htT=new THREE.DataTexture(h,HN,HN,THREE.RedFormat,THREE.HalfFloatType);htT.magFilter=htT.minFilter=THREE.LinearFilter;htT.needsUpdate=true;G.uHt.value=htT}""")
R("function applyQuality(q,first){quality=q;Q=QUAL[q];dyn=1;calm(3);gov.top=9;gov.stuck=0;if(!first){makeSurfaces();","function applyQuality(q,first){quality=q;Q=QUAL[q];dyn=1;calm(3);gov.top=9;gov.stuck=0;if(!first){makeSurfaces();makeGroundSurf(loadedMap);makePebbles();")
R("await bar('Painting rust onto things',16);makeSurfaces();","await bar('Painting rust onto things',10);await Promise.all([needHull(),needTex('flats'),needRocks()]);await bar('Painting rust onto things',22);makeSurfaces();")
R("$('waitT').textContent=pick(LOADS);if(!step.test)await breathe()}","$('waitT').textContent=pick(LOADS);if(!step.test)await breathe();await needTex(need)}")
# ---------------------------------------------------------------- scanned boulders
R("let grassMesh;const rockGeo=[];","""let grassMesh;const rockGeo=[];
const RM=%s;let rockBin=null;const needRocks=()=>fetch('./mdl/rocks.bin').then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).then(b=>rockBin=b).catch(()=>{console.warn('The scanned rocks did not load, using carved ones.')});
/* a scanned boulder, welded, with smooth normals */
function scanRock(v){const m=RM[v*2],g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(rockBin.slice(m.o,m.o+m.v*12)),3));g.setIndex(new THREE.BufferAttribute(new Uint16Array(rockBin.slice(m.o+m.v*12,m.o+m.v*12+m.i*2)),1));g.computeVertexNormals();return g.toNonIndexed()}""" % json.dumps(rmeta,separators=(',',':')))
R("const g=new THREE.IcosahedronGeometry(1,quality==='low'?2:4),p=g.attributes.position,s=v*13.7;for(","const g=rockBin?scanRock(v):new THREE.IcosahedronGeometry(1,quality==='low'?2:4),p=g.attributes.position,s=v*13.7;if(!rockBin)for(")
R("p.setXYZ(i,_v.x*q*1.15,_v.y*q*.8,_v.z*q)}g.computeVertexNormals();","p.setXYZ(i,_v.x*q*1.15,_v.y*q*.8,_v.z*q)}if(!rockBin)g.computeVertexNormals();")
R("k.set({c:'#6d5b48',l:L.rust,s:.8});const go=","k.set({c:'#a08a72',l:L.bark,s:.9});const go=")
# ---------------------------------------------------------------- grass and stones
R("for(let i=0;i<11;i++){const a=r()*TAU,l=.35+r()*.6,o=.05+r()*.2,","for(let i=0;i<17;i++){const a=r()*TAU,l=.30+r()*.62,o=.04+r()*.30,")
R("ds=lin('#6b5f33'),t=lin('#c9b777');","ds=lin(i%4?'#5d5530':'#4c4a2a'),t=lin(['#c9b777','#d8c88c','#a99a5c'][i%3]);")
R("transformed*=1.-kill;","transformed*=1.-kill;vC0=.72+.56*fract(sin(dot(io.xz,vec2(12.9,78.2)))*43758.5);")
R("uniform sampler2D uPaint;varying vec3 vWp;').replace('#include <begin_vertex>'","uniform sampler2D uPaint;varying vec3 vWp;varying float vC0;').replace('#include <begin_vertex>'")
R("`#include <common>\\nvarying vec3 vWp;${glslFog}`).replace('#include <normal_fragment_begin>'","`#include <common>\\nvarying vec3 vWp;varying float vC0;uniform float uT;${glslFog}${glslTBN}${glslAir}`).replace('#include <color_fragment>','#include <color_fragment>\\ndiffuseColor.rgb*=vC0;').replace('#include <aomap_fragment>','reflectedLight.directDiffuse*=cloudS(vWp);float bk=pow(max(dot(normalize(vWp-cameraPosition),uSun),0.),3.);reflectedLight.directDiffuse+=diffuseColor.rgb*uGl*bk*.5;').replace('#include <fog_fragment>',airFog).replace('#include <normal_fragment_begin>'")
R("Object.assign(s.uniforms,{uT:G.uT,uFog:G.uFog,uFow:G.uFow,uPaint:G.uPaint});","Object.assign(s.uniforms,{uT:G.uT,uFog:G.uFog,uFow:G.uFow,uPaint:G.uPaint,uCl:G.uCl,uSun:G.uSun,uGl:G.uGl});")
R("/* ================= fog of war ================= */","""/* ---- small stones: only to look at, so they never block anything ---- */
let pebB=null;function makePebbles(){if(pebB){scene.remove(pebB.mesh);pebB.mesh.geometry.dispose();pebB.mesh.dispose();pebB=null}if(!Q.peb||!loadedMap)return;const r=rng(909+MP.o),g=new THREE.IcosahedronGeometry(1,1),p=g.attributes.position;for(let i=0;i<p.count;i++){_v.fromBufferAttribute(p,i).normalize();const q=.72+.5*fbm(_v.x*1.7+3,_v.y*1.9+_v.z*1.6+5,2);p.setXYZ(i,_v.x*q*1.2,_v.y*q*.7,_v.z*q)}
  const k=new Kit();k.set({c:'#ffffff',l:L.rock,s:.9});k.tris(Array.from(p.array),null,null);pebB=new Batch(k.build(),Q.peb);const M=m4(),liq=BM.lem[0]>1;for(let i=0;i<Q.peb*9&&pebB.n<Q.peb;i++){const x=r()*W,z=r()*W,n=fbm(x*.09+31,z*.09+12,3),h=hAt(x,z);if(n<.50+r()*.2||h<WATER+(liq?.5:.02))continue;if(BASE.some(b=>hypot(x-b.x,z-b.z)<16))continue;const d=laneD(x,z);if(d<2.2&&r()<.8)continue;const sz=.05+r()**3*.26;M.compose(_v.set(x,h-sz*.1,z),_q.setFromEuler(_e.set(r()*TAU,r()*TAU,0)),_s.set(sz,sz*(.6+r()*.5),sz));pebB.add(M,NEUT)}pebB.flush();pebB.mesh.castShadow=quality==='ultra'}

/* ================= fog of war ================= */""")
R("makeTerrain();makeScenery();makeMapImg();return true}","makeTerrain();makeScenery();makePebbles();makeMapImg();return true}")
# ---------------------------------------------------------------- smoke, fire and sparks that take the light
R("const PMAX=2600,","const PMAX=4200,")
R("uniforms:{uN:{value:noiseTex},uSun:G.uSun}","uniforms:{uN:{value:noiseTex},uSun:G.uSun,uHz:G.uHz,uGl:G.uGl}")
R("uniform sampler2D uN;void main(){float r=length(p),k=vc.x,g=vc.z;","uniform sampler2D uN;uniform vec3 uSun,uHz,uGl;void main(){float r=length(p),k=vc.x,g=vc.z;")
R("float n=texture2D(uN,p*.28+vc.w).r,n2=texture2D(uN,p*.75-vc.w).r;float d=smoothstep(1.,.2,r+(1.-n)*.62-.12);","vec2 pw=p+(texture2D(uN,p*.2+vc.w*3.+g*.12).rg-.5)*.35;float n=texture2D(uN,pw*.28+vc.w).r,n2=texture2D(uN,pw*.8-vc.w+g*.05).r,n3=texture2D(uN,pw*1.9+vc.w*2.).r;float d=smoothstep(1.,.2,r+(1.-n)*.62-.12+(1.-n3)*.10);")
R("float al=d*vb.a*(.55+.5*n2);float li=.5+.55*clamp(-p.x*.55+p.y*.7+n*.8-.2,0.,1.);o=vec4(vb.rgb*li*al,al);","float al=d*vb.a*(.50+.45*n2+.12*n3);float cr=cos(vc.y),sr=sin(vc.y);vec2 pr=vec2(p.x*cr-p.y*sr,p.x*sr+p.y*cr);vec3 sv=normalize((viewMatrix*vec4(uSun,0.)).xyz);vec3 nn=normalize(vec3(pr+(vec2(n2,n3)-.5)*1.1,sqrt(max(.08,1.-r*r))));float df=clamp(dot(nn,sv)*.65+.35,0.,1.);float bk=pow(max(0.,-sv.z),2.)*(1.-d)*.8;vec3 lt=uHz*.55+uGl*(df*df*1.25+bk);lt=mix(vec3(dot(lt,vec3(.33))),lt,.75);o=vec4(vb.rgb*max(lt,vec3(.16))*al,al);")
R("mix(vec3(2.4,.72,.08),vec3(5.,3.2,1.3),smoothstep(.45,.95,h))","mix(vec3(2.6,.78,.10),vec3(6.2,4.1,1.9),smoothstep(.45,.95,h+n3*.12-.05))")
R("if(s>1)part(4,x,g+.25,z,s*.6,.35,{gs:s*7,c:[1.3,.95,.6],o:.5});","if(s>1){part(4,x,g+.25,z,s*.6,.35,{gs:s*7,c:[1.3,.95,.6],o:.5});for(let i=0;i<9;i++){const a=i/9*TAU+rnd(.5),v=rnd(5,8)*sqrt(s);part(0,x,g+.25,z,s*.35,rnd(.7,1.3),{gs:s*1.1,vx:cos(a)*v,vz:sin(a)*v,vy:rnd(.1,.5),dr:3.4,c:DST,o:.55})}for(let i=0;i<3+s;i++)part(2,x,y+.4,z,.022,rnd(1.2,2.6),{vx:rnd(-3,3)*s,vy:rnd(3,8),vz:rnd(-3,3)*s,g:5,dr:.8,c:[4.2,1.5,.25]})}")
# ---------------------------------------------------------------- picture finish
R("c=mix(c,c*c*(3.-2.*c),.32);c+=vec3(-.012,.0,.022)*(1.-l)*(1.-l);c*=vec3(1.02,1.,.965);vec2 q=vUv-.5;c*=1.-dot(q,q)*.42;","c=mix(c,c*c*(3.-2.*c),.24);c+=vec3(-.010,.001,.018)*(1.-l)*(1.-l);c*=vec3(1.015,1.,.975);vec2 q=vUv-.5;c*=1.-dot(q,q)*.30;c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.;")
R("await bar('Waking up DOLORES',80);makePost();","await bar('Waking up DOLORES',80);makePost();")
# ---------------------------------------------------------------- title
R('  <h1>Acceptable <br>Losses</h1>\n','  <h1>Acceptable <br>Losses <small class="beta">Beta 0.9</small></h1>\n')
R("</style>\n<section id=\"title\">","#title h1 .beta{display:inline-block;vertical-align:middle;font:700 clamp(15px,1.7vw,22px)/1 var(--f);color:#23261f;background:#c8dc1e;padding:7px 11px 6px;border-radius:3px;transform:rotate(-3deg);text-shadow:none;margin-left:.5em;letter-spacing:.02em}\n</style>\n<section id=\"title\">")
R("resNote(){$('resT')","resNote(){$('resT')")
R("window.game={govern,","window.game={get landAt(){return landAt},needTex,G,stepFX,govern,")
os.makedirs(OUT,exist_ok=True)
for d in ('vendor','fonts'): shutil.copytree(SRC+d,OUT+d,dirs_exist_ok=True)
for d in ('tex','mdl','art'): os.makedirs(OUT+d,exist_ok=True)
shutil.copytree(B+'_al/out/tex',OUT+'tex',dirs_exist_ok=True)
shutil.copy(B+'_al/out/rocks.bin',OUT+'mdl/rocks.bin')
if os.path.exists(B+'_al/tools/extra.py'): exec(open(B+'_al/tools/extra.py').read())
open(OUT+'index.html','w',encoding='utf-8').write(s); print('built',len(s))
