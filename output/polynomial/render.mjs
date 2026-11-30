import fs from 'node:fs';
import path from 'node:path';
import { createMarkdownProcessor } from '../../node_modules/.pnpm/@astrojs+markdown-remark@6.3.7/node_modules/@astrojs/markdown-remark/dist/index.js';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
const dir = path.dirname(new URL(import.meta.url).pathname).replace(/^\/(\w:)/, '$1');
const mdPath = path.join(dir,'03_icpc_polynomial.md');
let md = fs.readFileSync(mdPath,'utf8');
if (!md.includes('#pragma once')) {
  md += '\n```cpp\n' + fs.readFileSync(path.join(dir,'polynomial.hpp'),'utf8') + '```\n';
  fs.writeFileSync(mdPath,md);
}
const processor = await createMarkdownProcessor({remarkPlugins:[remarkMath],rehypePlugins:[[rehypeKatex,{throwOnError:true,strict:'error'}]]});
const result = await processor.render(md);
if(result.code.includes('katex-error')) throw new Error('KaTeX error');
const css = fs.readFileSync('node_modules/katex/dist/katex.min.css','utf8');
fs.cpSync('node_modules/katex/dist/fonts',path.join(dir,'fonts'),{recursive:true});
fs.writeFileSync(path.join(dir,'preview.html'),`<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ICPC 多项式赛场速查</title><style>${css}
body{max-width:960px;margin:40px auto;padding:0 24px;font:16px/1.8 system-ui,sans-serif;color:#1f2937}h1{font-size:28px}h2{font-size:22px;margin-top:36px;border-bottom:1px solid #ddd}table{display:block;overflow-x:auto;border-collapse:collapse;font-size:14px}th,td{padding:8px 12px;border:1px solid #ddd;text-align:left}pre{padding:18px;overflow:auto;font-size:13px;line-height:1.6;border-radius:8px}code{font-family:Consolas,monospace}.katex-display{overflow-x:auto;overflow-y:hidden;padding:6px 0}a{color:#2563eb}@media print{body{margin:0;font-size:11px}pre{white-space:pre-wrap;overflow-wrap:anywhere}h2{break-after:avoid}}
</style><body>${result.code}</body></html>`);
console.log(JSON.stringify({headings:result.metadata.headings.length,mathNodes:(result.code.match(/class="katex"/g)||[]).length,codeFences:(md.match(/^```cpp/gm)||[]).length,htmlBytes:result.code.length}));
