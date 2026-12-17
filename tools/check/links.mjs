// 檢查 docs/*.md 裡所有站內連結 [..](X.md#錨點)：目標檔存在、錨點用 github-slugger 重算後也存在。
// 用法：node tools/check/links.mjs
import fs from 'fs';
import GithubSlugger from 'github-slugger';
const dir=new URL('../../docs/',import.meta.url).pathname;
const files=fs.readdirSync(dir).filter(f=>f.endsWith('.md'));
const slugs={};
for(const f of files){
  const sl=new GithubSlugger();const set=new Set();let fence=false;
  for(const line of fs.readFileSync(dir+f,'utf8').split('\n')){
    if(line.startsWith('```')){fence=!fence;continue}
    if(fence)continue;
    const m=line.match(/^(#{1,6})\s+(.*)$/);if(!m)continue;
    const t=m[2].replace(/\[([^\]]+)\]\([^)]*\)/g,'$1').replace(/[`*]/g,'').trim();
    set.add(sl.slug(t));
  }
  slugs[f]=set;
}
let tot=0;const bad=[],nofile=[];
for(const f of files){
  const t=fs.readFileSync(dir+f,'utf8');
  for(const m of t.matchAll(/\]\((?:\.\/)?([A-Za-z0-9_-]+\.md)(?:#([^)]*))?\)/g)){
    tot++;
    if(!slugs[m[1]]){nofile.push([f,m[1]]);continue}
    if(m[2]&&!slugs[m[1]].has(decodeURIComponent(m[2])))bad.push([f,m[1],m[2]]);
  }
}
console.log('md 內的站內連結',tot,'目標檔不存在',nofile.length,'錨點找不到(用 github-slugger 重算)',bad.length);
if(nofile.length)console.log(JSON.stringify(nofile.slice(0,20)));
if(bad.length)console.log(JSON.stringify(bad.slice(0,20)));
process.exitCode=(nofile.length||bad.length)?1:0;
