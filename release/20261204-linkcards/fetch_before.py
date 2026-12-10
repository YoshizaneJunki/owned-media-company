"""#14・#36・#42 の本番の本文（raw）を、変える前の控えとして保存する。読むだけ。リポジトリの直下で動かす"""
import os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import wp_remote_post as w
w.AUTH = w.auth_header()
for num, pid in [('014', 8105), ('036', 7985), ('042', 8118)]:
    p = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % pid)
    with open(os.path.join(HERE, 'live-before-%s.html' % num), 'w', encoding='utf-8', newline='') as f:
        f.write(p['content']['raw'])
    print(num, pid, p['status'], p['modified'], len(p['content']['raw']))
