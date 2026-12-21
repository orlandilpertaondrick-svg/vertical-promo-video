"""新建一个宣传片项目：把起步工程（引擎、品牌、组件、字体、音效、工具）和一部样例片复制到目标文件夹。

用法：
  python3 -I ~/.claude/skills/vertical-promo-video/scripts/new_project.py <目标文件夹> [--from=jiance | --from=town]

生成：
  <目标>/film.html          从样例复制，作为起点（改法见 references/components.md「换行业替换清单」）
  <目标>/逐镜脚本.md         脚本填空模板（先写脚本、对齐后再动画面）
  <目标>/逐镜脚本_样例.md     样例片的脚本，对照着写
  <目标>/img/ 等             样例自带的素材和专用工具（town：8 张底图、tools/mix_ai_music.py）
  <目标>/lib/ fonts/ audio/ tools/    固定部分，一般不改
  <目标>/out/               成片、封面、质检图都输出到这里
项目自带一份工具，模版以后升级不会影响已经做完的片子。
目标文件夹必须不存在或为空；只往目标文件夹里写，中途失败会删掉这次创建的东西，不留半成品。
"""
import os, shutil, sys

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED = ['starter/lib/engine.js', 'starter/lib/brand.js', 'starter/lib/components.js',
            'starter/lib/engine.css', 'starter/lib/brand.css', 'starter/lib/components.css',
            'starter/fonts/NotoSansSC-VF.ttf', 'starter/fonts/Inter-VF.ttf',
            'starter/tools/render.py', 'starter/tools/check.py', 'starter/tools/gen_music.py',
            'templates/script-template.md']
SFX = ['ding', 'pop', 'key', 'type', 'whoosh', 'suck', 'impact', 'stamp', 'wood', 'success', 'riser'] + [f'pluck{i}' for i in range(6)]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        raise SystemExit(__doc__)
    dst = os.path.abspath(os.path.expanduser(args[0]))
    src = next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--from=')), 'jiance')
    ex = os.path.join(SKILL, 'examples', src)
    # 1. 先校验：样例、必需文件、音效、目标文件夹
    if not os.path.isfile(os.path.join(ex, 'film.html')):
        raise SystemExit(f'没有样例 {src}，可选：{sorted(os.listdir(os.path.join(SKILL, "examples")))}')
    missing = [p for p in REQUIRED if not os.path.isfile(os.path.join(SKILL, p))]
    missing += [f'starter/audio/{n}.wav' for n in SFX if not os.path.isfile(os.path.join(SKILL, 'starter', 'audio', f'{n}.wav'))]
    if missing:
        raise SystemExit('模版不完整，缺少：\n  ' + '\n  '.join(missing) + '\n（字体和音效随模版仓库一起发布，重新下载完整仓库即可）')
    if os.path.exists(dst) and (not os.path.isdir(dst) or os.listdir(dst)):
        raise SystemExit(f'{dst} 已存在且不是空文件夹，为避免覆盖已停止（换一个新文件夹）')
    # 2. 只往目标文件夹里写（不在旁边建临时目录，写入范围受限的环境也能用）
    top = dst                                 # 这次要新建的最上层文件夹；失败时连它一起删
    while not os.path.exists(os.path.dirname(top)):
        top = os.path.dirname(top)
    existed = os.path.isdir(dst)              # 原来就有的空文件夹：失败时只清空，不删它
    os.makedirs(dst, exist_ok=True)
    try:
        for d in ('lib', 'fonts', 'audio', 'tools'):
            shutil.copytree(os.path.join(SKILL, 'starter', d), os.path.join(dst, d))
        shutil.copy2(os.path.join(ex, 'film.html'), os.path.join(dst, 'film.html'))
        shutil.copy2(os.path.join(SKILL, 'templates', 'script-template.md'), os.path.join(dst, '逐镜脚本.md'))
        if os.path.isfile(os.path.join(ex, '逐镜脚本.md')):
            shutil.copy2(os.path.join(ex, '逐镜脚本.md'), os.path.join(dst, '逐镜脚本_样例.md'))
        for d in sorted(os.listdir(ex)):      # 样例自带的素材和专用工具（例：town 的 img/、tools/）
            if os.path.isdir(os.path.join(ex, d)):
                shutil.copytree(os.path.join(ex, d), os.path.join(dst, d), dirs_exist_ok=True)
        os.makedirs(os.path.join(dst, 'out'))
    except BaseException:
        if existed:
            for n in os.listdir(dst):         # 开始前确认过是空的，所以里面都是这次放进去的
                p = os.path.join(dst, n)
                shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)
        else:
            shutil.rmtree(top, ignore_errors=True)
        raise
    print(f'已创建 {dst}（起点：examples/{src}）')
    print('下一步：')
    print(f'  1. 写 {os.path.join(dst, "逐镜脚本.md")}，和需求方对齐')
    guide = 'references/style-town.md，先改开头的 CONTENT' if src == 'town' else 'references/components.md 的「换行业替换清单」逐项替换'
    print(f'  2. 改 film.html（照 {guide}）；')
    print('     浏览器打开它可拖动预览，地址后加 #12.5 定位到第 12.5 秒')
    print(f'  3. cd "{dst}" && python3 -I tools/check.py      质检')
    print(f'  4. cd "{dst}" && python3 -I tools/render.py     导出 out/成片.mp4 + out/成片_封面.png')


if __name__ == '__main__':
    main()
