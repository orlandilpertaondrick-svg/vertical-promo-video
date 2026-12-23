"""新建一个宣传片项目：把起步工程（引擎、品牌、组件、字体、音效、工具）和一部样例片复制到目标文件夹。

用法（<模版目录> = 这个仓库所在的文件夹；就在仓库里时直接写 scripts/new_project.py）：
  python3 -I "<模版目录>/scripts/new_project.py" "<目标文件夹>" [--from jiance | --from town] [--lang en]

  --from   起点样例：jiance = 界面卡片风（默认），town = 3D 微缩小镇风
  --lang   脚本模板和样例脚本的语言：zh（默认）或 en。film.html 里的字幕是中文，两种都一样

生成：
  <目标>/film.html          从样例复制，作为起点（改法见 references/components.md「换行业替换清单」）
  <目标>/逐镜脚本.md         脚本填空模板（先写脚本、对齐后再动画面）；--lang en 时叫 storyboard.md
  <目标>/逐镜脚本_样例.md     样例片的脚本，对照着写；--lang en 时叫 storyboard_example.md
  <目标>/img/ 等             样例自带的素材和专用工具（town：8 张底图、tools/mix_ai_music.py）
  <目标>/lib/ fonts/ audio/ tools/    固定部分，一般不改
  <目标>/out/               成片、封面、质检图都输出到这里
项目自带一份工具，模版以后升级不会影响已经做完的片子。
目标文件夹必须不存在或为空；只往目标文件夹里写，中途失败会删掉这次创建的东西，不留半成品。
"""
import argparse, os, re, shutil, sys

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED = ['starter/lib/engine.js', 'starter/lib/brand.js', 'starter/lib/components.js',
            'starter/lib/engine.css', 'starter/lib/brand.css', 'starter/lib/components.css',
            'starter/fonts/NotoSansSC-VF.ttf', 'starter/fonts/Inter-VF.ttf',
            'starter/tools/render.py', 'starter/tools/check.py', 'starter/tools/gen_music.py']
SFX = ['ding', 'pop', 'key', 'type', 'whoosh', 'suck', 'impact', 'stamp', 'wood', 'success', 'riser'] + [f'pluck{i}' for i in range(6)]


def film_assets(film):
    """film.html 里写死的 img/ 图片。少一张画面就空一块，建项目时就要发现。"""
    with open(film, encoding='utf-8') as f:
        return sorted(set(re.findall(r'''["'(](img/[^"'()\s+]+\.(?:jpg|jpeg|png|webp|svg))["')]''', f.read())))


def main():
    examples = sorted(n for n in os.listdir(os.path.join(SKILL, 'examples'))
                      if os.path.isfile(os.path.join(SKILL, 'examples', n, 'film.html')))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('dst', metavar='目标文件夹')
    ap.add_argument('--from', dest='src', default='jiance', choices=examples)
    ap.add_argument('--lang', default='zh', choices=['zh', 'en'])
    opt = ap.parse_args()                     # 写错的参数直接报错，不会悄悄用默认样例建出来
    dst, src, en = os.path.abspath(os.path.expanduser(opt.dst)), opt.src, opt.lang == 'en'
    ex = os.path.join(SKILL, 'examples', src)
    script_tpl = os.path.join(SKILL, *(['en', 'templates'] if en else ['templates']), 'script-template.md')
    script_ex = os.path.join(SKILL, 'en', 'examples', src, 'storyboard.md') if en else os.path.join(ex, '逐镜脚本.md')
    script_out, sample_out = ('storyboard.md', 'storyboard_example.md') if en else ('逐镜脚本.md', '逐镜脚本_样例.md')
    # 1. 先校验：样例、必需文件、音效、目标文件夹
    missing = [p for p in REQUIRED if not os.path.isfile(os.path.join(SKILL, p))]
    missing += [f'starter/audio/{n}.wav' for n in SFX if not os.path.isfile(os.path.join(SKILL, 'starter', 'audio', f'{n}.wav'))]
    missing += [os.path.relpath(p, SKILL) for p in (script_tpl, script_ex) if not os.path.isfile(p)]
    missing += [f'examples/{src}/{n}' for n in film_assets(os.path.join(ex, 'film.html')) if not os.path.isfile(os.path.join(ex, n))]
    if missing:
        raise SystemExit('模版不完整，缺少：\n  ' + '\n  '.join(missing) + '\n（字体和音效随模版仓库一起发布，重新下载完整仓库即可）')
    if os.path.exists(dst) and (not os.path.isdir(dst) or os.listdir(dst)):
        raise SystemExit(f'{dst} 已存在且不是空文件夹，为避免覆盖已停止（换一个新文件夹）')
    # 2. 只往目标文件夹里写（不在旁边建临时目录，写入范围受限的环境也能用）
    made, p = [], dst                         # 这次新建的各级文件夹，由里到外；失败时逐级删，里面有别的东西就停
    while not os.path.isdir(p):
        made.append(p)
        p = os.path.dirname(p)
    os.makedirs(dst, exist_ok=True)
    mine = ['lib', 'fonts', 'audio', 'tools', 'out', 'film.html', script_out, sample_out]
    mine += [d for d in os.listdir(ex) if os.path.isdir(os.path.join(ex, d))]
    try:
        for d in ('lib', 'fonts', 'audio', 'tools'):
            shutil.copytree(os.path.join(SKILL, 'starter', d), os.path.join(dst, d))
        shutil.copy2(os.path.join(ex, 'film.html'), os.path.join(dst, 'film.html'))
        shutil.copy2(script_tpl, os.path.join(dst, script_out))
        shutil.copy2(script_ex, os.path.join(dst, sample_out))
        for d in sorted(os.listdir(ex)):      # 样例自带的素材和专用工具（例：town 的 img/、tools/）
            if os.path.isdir(os.path.join(ex, d)):
                shutil.copytree(os.path.join(ex, d), os.path.join(dst, d), dirs_exist_ok=True)
        os.makedirs(os.path.join(dst, 'out'))
    except BaseException:
        for n in mine:                        # 只删这次会放进去的那几项
            p = os.path.join(dst, n)
            if os.path.isdir(p) and not os.path.islink(p):
                shutil.rmtree(p, ignore_errors=True)
            elif os.path.lexists(p):
                os.remove(p)
        for p in made:
            try:
                os.rmdir(p)                   # 只删得掉空文件夹：别的程序同时放了东西进来，就原样留着
            except OSError:
                break
        raise
    print(f'已创建 {dst}（起点：examples/{src}）')
    print('下一步：')
    print(f'  1. 写 {os.path.join(dst, script_out)}，和需求方对齐')
    guide = 'references/style-town.md，先改开头的 CONTENT' if src == 'town' else 'references/components.md 的「换行业替换清单」逐项替换'
    print(f'  2. 改 film.html（照 {guide}）；')
    print('     浏览器打开它可拖动预览，地址后加 #12.5 定位到第 12.5 秒')
    print(f'  3. cd "{dst}" && python3 -I tools/check.py      质检')
    print(f'  4. cd "{dst}" && python3 -I tools/render.py     导出 out/成片.mp4 + out/成片_封面.png')


if __name__ == '__main__':
    main()
