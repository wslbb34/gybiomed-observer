#!/usr/bin/env python3
"""Update observer homepage member area and redirect legacy nested sites."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / 'index.html'

def must_replace(s: str, old: str, new: str, count: int = 1) -> str:
    n = s.count(old)
    if n != count:
        raise SystemExit(f'expected {count} occurrences, got {n}: {old[:100]!r}')
    return s.replace(old, new)

def transform_observer(html: str) -> str:
    if 'member-site-row' in html and 'site:"https://hj.gbio.duckdns.org/"' in html:
        print('index.html already updated')
        return html

    old = '.member-more{font-size:12px;color:#1a5aa3}\n'
    new = old + (
        '.member-site-link{color:#14539a;text-decoration:none;border-bottom:1px solid rgba(20,83,154,.35);transition:color .15s,border-color .15s}\n'
        '.member-site-link:hover,.member-site-link:focus{color:#0b4da2;border-bottom-color:#0b4da2}\n'
        '.member-site-row{clear:both;display:flex;align-items:center;justify-content:space-between;gap:10px;margin:0 0 12px;padding:9px 12px;background:#f2f7fd;border:1px solid #d6e4f4;border-radius:2px;font-size:13px;color:#3c5674;line-height:1.6}\n'
        '.member-site-row a{flex:none;color:#14539a;text-decoration:none;font-weight:700}\n'
        '.member-site-row a:hover{text-decoration:underline}\n'
    )
    html = must_replace(html, old, new, 1)

    old = 'id:"m2",name:"贵阳衡济生物科技有限公司",type:"理事单位",field:"创新药研发",join:"2018 年",short:'
    new = 'id:"m2",name:"贵阳衡济生物科技有限公司",type:"理事单位",field:"创新药研发",join:"2018 年",site:"https://hj.gbio.duckdns.org/",short:'
    html = must_replace(html, old, new, 1)
    old = 'id:"m5",name:"贵阳澄明医院",type:"会员单位",field:"医疗机构",join:"2019 年",short:'
    new = 'id:"m5",name:"贵阳澄明医院",type:"会员单位",field:"医疗机构",join:"2019 年",site:"https://chengming.gbio.duckdns.org/",short:'
    html = must_replace(html, old, new, 1)

    old_block = '''      <li><a href="./衡济生物官网/" target="_blank">衡济生物官网：关于终止 HJ-017 Ⅱ期临床研究的公告</a></li>
      <li><a href="./澄明医院药物临床试验机构/" target="_blank">贵阳澄明医院药物临床试验机构：机构概况与在研项目</a></li>
      <li><a href="#" class="open-article" data-id="a16">公共实验平台二期进入设备调试，预计三季度试运行</a></li>
      <li><a href="#" class="open-article" data-id="a13">临床试验机构监督检查：三个常见关注点</a></li>'''
    new_block = '''      <li><a href="#" class="open-article" data-id="a16">公共实验平台二期进入设备调试，预计三季度试运行</a></li>
      <li><a href="#" class="open-article" data-id="a13">临床试验机构监督检查：三个常见关注点</a></li>
      <li><a href="#" class="open-article" data-id="a15">澄明医院开展第一季度例行检查</a></li>
      <li><a href="#" class="open-article" data-id="a12">黔岭药业两个品种通过一致性评价</a></li>'''
    html = must_replace(html, old_block, new_block, 1)

    old = '        <div><h3>${m.name}</h3><span class="member-badge ${typeClass(m.type)}">${m.type}</span><span class="member-field">${m.field}</span></div>'
    new = '        <div><h3>${m.site ? `<a class="member-site-link" href="${m.site}" target="_blank" rel="noopener" title="访问${esc(m.name)}官网">${esc(m.name)} ↗</a>` : esc(m.name)}</h3><span class="member-badge ${typeClass(m.type)}">${m.type}</span><span class="member-field">${m.field}</span></div>'
    html = must_replace(html, old, new, 1)
    old = '      <span class="member-more">查看单位简介 →</span>'
    new = '      <span class="member-more">查看单位简介${m.site?\' / 访问官网\':\'\'} →</span>'
    html = must_replace(html, old, new, 1)

    old = '''  const html = `<div class="member-avatar">${esc(m.name.replace(/^贵阳|^贵州/,'').slice(0,2))}</div>
    <div class="member-modal-meta"><b>${esc(m.name)}</b><br>${m.type} ｜ ${m.field} ｜ 入会时间：${m.join}<br>办公地址：${m.addr}</div>
    <div class="member-modal-text"><p style="margin:0 0 10px">${m.profile}</p><p style="margin:0;color:#7c8882;font-size:12px">以上信息由会员单位提供，仅用于行业交流。</p></div>`;'''
    new = '''  const siteRow = m.site ? `<div class="member-site-row"><span>官方网站：${esc(m.site.replace(/^https?:\\/\\//,'').replace(/\\/$/,''))}</span><a href="${m.site}" target="_blank" rel="noopener">访问官网 →</a></div>` : '';
  const html = `<div class="member-avatar">${esc(m.name.replace(/^贵阳|^贵州/,'').slice(0,2))}</div>
    <div class="member-modal-meta"><b>${esc(m.name)}</b><br>${m.type} ｜ ${m.field} ｜ 入会时间：${m.join}<br>办公地址：${m.addr}</div>
    ${siteRow}
    <div class="member-modal-text"><p style="margin:0 0 10px">${m.profile}</p><p style="margin:0;color:#7c8882;font-size:12px">以上信息由会员单位提供，仅用于行业交流。</p></div>`;'''
    html = must_replace(html, old, new, 1)

    old = '''  const open = e.target.closest('.open-article');
  if(open){ e.preventDefault(); const id=open.dataset.id; if(location.hash === '#/article/'+id){ renderRoute(); } else { location.hash = '#/article/'+id; } return; }
  const mem = e.target.closest('[data-member]');'''
    new = '''  const open = e.target.closest('.open-article');
  if(open){ e.preventDefault(); const id=open.dataset.id; if(location.hash === '#/article/'+id){ renderRoute(); } else { location.hash = '#/article/'+id; } return; }
  if(e.target.closest('.member-site-link')){ return; }
  const mem = e.target.closest('[data-member]');'''
    html = must_replace(html, old, new, 1)

    html = html.replace('href="./衡济生物官网/"', 'href="https://hj.gbio.duckdns.org/"')
    html = html.replace('href="./澄明医院药物临床试验机构/"', 'href="https://chengming.gbio.duckdns.org/"')
    if './衡济生物官网/' in html or './澄明医院药物临床试验机构/' in html:
        raise SystemExit('leftover relative external site links remain')
    return html

def redirect_html(to: str) -> str:
    esc = to.replace('&', '&amp;').replace('"', '&quot;')
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>页面已迁移</title>
<meta http-equiv="refresh" content="0; url={esc}">
<link rel="canonical" href="{esc}">
<style>body{{font-family:-apple-system,"Microsoft YaHei",sans-serif;background:#f4f7fb;color:#33465e;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0}}div{{background:#fff;border:1px solid #d7e2ef;padding:26px 30px;max-width:460px;line-height:1.8;font-size:14px}}a{{color:#14539a}}</style>
</head>
<body><div>该页面已迁移至独立站点，正在跳转……<br><a href="{esc}">如果没有自动跳转，请点击这里</a></div>
<script>location.replace({to!r});</script>
</body>
</html>
'''

def main() -> None:
    html = INDEX.read_text(encoding='utf-8')
    new = transform_observer(html)
    if new != html:
        INDEX.write_text(new, encoding='utf-8')
        print(f'index.html updated: {len(html)} -> {len(new)} chars')

    redirects = {
        '衡济生物官网/index.html': 'https://hj.gbio.duckdns.org/',
        '衡济生物官网/办公区实景/index.html': 'https://hj.gbio.duckdns.org/办公区实景/',
        '澄明医院药物临床试验机构/index.html': 'https://chengming.gbio.duckdns.org/',
        'EDC/index.html': 'https://hj.gbio.duckdns.org/EDC/',
        'EDC协作门户/index.html': 'https://hj.gbio.duckdns.org/EDC/',
        'A-07归档终端/index.html': 'https://hj.gbio.duckdns.org/A-07归档终端/',
        '冷链监测旧节点/index.html': 'https://chengming.gbio.duckdns.org/冷链监测旧节点/',
    }
    for rel, target in redirects.items():
        p = ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        content = redirect_html(target)
        if not p.exists() or p.read_text(encoding='utf-8') != content:
            p.write_text(content, encoding='utf-8')
            print('redirect stub updated:', rel)

if __name__ == '__main__':
    main()
