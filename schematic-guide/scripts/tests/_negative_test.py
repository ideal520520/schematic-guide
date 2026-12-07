# -*- coding: utf-8 -*-
"""负向测试：故意制造 5 类错误，验证门禁脚本能拦住。"""
import json, os, shutil, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
demo = os.path.join(root, 'work', 'DEMO')
bad = os.path.join(root, 'work', 'DEMO_BAD')
if os.path.exists(bad):
    shutil.rmtree(bad)
shutil.copytree(demo, bad)

def run(script, *args):
    r = subprocess.run([sys.executable, os.path.join(root, 'scripts', script)] + list(args),
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.returncode, (r.stdout or '').strip().splitlines()[:3]

# 1 删掉 brief.json 的 profile
b = json.load(open(os.path.join(bad, 'brief.json'), encoding='utf-8'))
b['profile'] = {}
json.dump(b, open(os.path.join(bad, 'brief.json'), 'w', encoding='utf-8'), ensure_ascii=False)

# 2 evidence 缺 quote
e = json.load(open(os.path.join(bad, 'evidence.json'), encoding='utf-8'))
e[0]['quote'] = ''
json.dump(e, open(os.path.join(bad, 'evidence.json'), 'w', encoding='utf-8'), ensure_ascii=False)

# 3 文档加悬空锚点 + 禁用词 + 删附录 C
p = os.path.join(bad, '原理图指导.md')
t = open(p, encoding='utf-8').read()
t = t.replace('[E:U5#Vout]', '[E:U9#Vxx]', 1)
t = t.replace('3.3V', '约 3.3V', 1)
t = t.replace('## 附录 C 验证记录', '')
open(p, 'w', encoding='utf-8').write(t)

# 4 失败器件从 §1 删除（把 §1 表格里的型号换成空）
t2 = open(p, encoding='utf-8').read().replace('MSM381A3729H9BPC', 'XXX')
open(p, 'w', encoding='utf-8').write(t2)

tests = [
    ('products(G8)', 'check_products.py', ['work/DEMO_BAD', '--stage=G8']),
    ('evidence', 'check_evidence.py', ['work/DEMO_BAD']),
    ('guide', 'check_guide.py', ['work/DEMO_BAD/原理图指导.md']),
]
for name, script, args in tests:
    code, lines = run(script, *args)
    print('== %-14s exit=%d' % (name, code))
    for l in lines:
        print('   ' + l)
shutil.rmtree(bad)
