import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {dequantize,weld,flatten,join} from '@gltf-transform/functions';import {MeshoptDecoder,MeshoptSimplifier as S} from 'meshoptimizer';import fs from 'fs';
await MeshoptDecoder.ready;await S.ready;const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const R='/home/claude/jorj1989f05/games/wildroot/r3d/a/m/',src=[['namaqualand_boulder_05',R],['rock_07',R],['rock_09',R],['moon_rock_05',R]];const out=[],meta=[];let off=0;
for(const[n,d]of src){const doc=await io.read(d+n+'.glb');await doc.transform(dequantize(),flatten());let P=[],I=[];
 for(const node of doc.getRoot().listNodes()){const m=node.getMesh();if(!m)continue;const M=node.getWorldMatrix();for(const pr of m.listPrimitives()){const a=pr.getAttribute('POSITION'),ix=pr.getIndices(),b=P.length/3,e=[];for(let i=0;i<a.getCount();i++){a.getElement(i,e);P.push(M[0]*e[0]+M[4]*e[1]+M[8]*e[2]+M[12],M[1]*e[0]+M[5]*e[1]+M[9]*e[2]+M[13],M[2]*e[0]+M[6]*e[1]+M[10]*e[2]+M[14])}for(let i=0;i<ix.getCount();i++)I.push(ix.getScalar(i)+b)}}
 // weld by position
 const mp=new Map(),rp=[],np=[];for(let i=0;i<P.length;i+=3){const k=P.slice(i,i+3).map(v=>Math.round(v*1e4)).join();if(!mp.has(k)){mp.set(k,np.length/3);np.push(P[i],P[i+1],P[i+2])}rp.push(mp.get(k))}
 I=I.map(i=>rp[i]);let lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(let i=0;i<np.length;i++){lo[i%3]=Math.min(lo[i%3],np[i]);hi[i%3]=Math.max(hi[i%3],np[i])}
 const c=lo.map((l,i)=>(l+hi[i])/2),s=2.1/Math.max(hi[0]-lo[0],hi[2]-lo[2]);const F=new Float32Array(np.map((v,i)=>(v-c[i%3])*s));
 for(const t of[2400,420]){const[ix,err]=S.simplify(new Uint32Array(I),F,3,Math.min(t*3,I.length),.2,[]);const u=new Map(),V=[],J=[];for(const i of ix){if(!u.has(i)){u.set(i,V.length/3);V.push(F[i*3],F[i*3+1],F[i*3+2])}J.push(u.get(i))}
  const v=new Float32Array(V),j=new Uint16Array(J.length%2?[...J,0]:J);meta.push({n,v:V.length/3,i:J.length,o:off});out.push(Buffer.from(v.buffer),Buffer.from(j.buffer));off+=v.byteLength+j.byteLength;console.log(n,'src tris',I.length/3,'->',J.length/3,'verts',V.length/3,'err',err.toFixed(3),'h',((hi[1]-lo[1])*s).toFixed(2))}}
fs.writeFileSync('/home/claude/_al/out/rocks.bin',Buffer.concat(out));fs.writeFileSync('/home/claude/_al/out/rocks.json',JSON.stringify(meta));
