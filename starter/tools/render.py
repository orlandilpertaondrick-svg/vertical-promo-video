"""导出成片：无头 Chrome 逐帧调用 film.html 的 seek(t) 截图 → H.264；按 window.CUES / MUSIC / BEDS 混音 → 两遍响度标准化。

在项目根目录运行：
  python3 -I tools/render.py                    完整导出，默认 out/成片.mp4 + out/成片_封面.png
  python3 -I tools/render.py 30 --out=out/成片_v2.mp4      （封面跟着叫 成片_v2_封面.png）
  python3 -I tools/render.py --audio            只重新混音（画面没改时用，几十秒）；带过 --out 的版本要带同一个 --out
  python3 -I tools/render.py --sfx-only         不带配乐（不是交付物，只在明确需要时用）
  python3 -I tools/render.py --page=film.html   指定页面
依赖：Chrome（找不到时用环境变量 WX_CHROME 指定可执行文件）、ffmpeg / ffprobe。只用 Python 标准库，兼容 Python 3.9（Mac 自带）。
Chrome 的临时配置放在系统临时目录；写入受限的环境可用环境变量 TMPDIR 指定位置（路径要短，比如 /tmp/wx：
超过约 100 个字符时 Chrome 建不了本地套接字，会启动即退出）。
发布规格：1080×1920、30fps、H.264（CRF 18）+ AAC 256k、响度 -14 LUFS / 真峰值目标 -1.5 dBTP（合格线 ≤ -1.0）、文件头前置。
验收在临时文件上做：合格才替换成片和封面；不合格时旧成片不动，新结果另存为 *_未通过.mp4，退出码 2。
"""
import base64, hashlib, json, math, os, re, shutil, signal, socket, struct, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path


def _opt(name, default):
    return next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith(f'--{name}=')), default)


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # 项目根目录（tools/ 的上一级）
PAGE_PATH = Path(ROOT, _opt('page', 'film.html')).resolve()
PAGE = PAGE_PATH.as_uri() + '?render=1'                                  # 路径里有 # 或空格也不会读错
OUT = os.path.abspath(os.path.join(ROOT, _opt('out', 'out/成片.mp4')))
COVER = os.path.splitext(OUT)[0] + '_封面.png'
COVER_TMP = COVER + f'.{os.getpid()}.part.png'
WORK = os.path.join(ROOT, 'out', '.work')                                # 中间文件
_page_key = hashlib.md5(f'{PAGE_PATH}|{OUT}'.encode()).hexdigest()[:10]   # 按页面和成片文件名区分：v1、v2 各留各的画面，--audio 不会把 v2 的画面混进 v1
SILENT = os.path.join(WORK, f'silent_{PAGE_PATH.stem}_{_page_key}.mp4')
AUDIO_ONLY = '--audio' in sys.argv
SFX_ONLY = '--sfx-only' in sys.argv
NO_COVER = '--no-cover' in sys.argv
FPS = next((int(a) for a in sys.argv[1:] if a.isdigit()), 30)
W, H = 1080, 1920
LUFS, TP, TP_OK = -14, -1.5, -1.0


def find_chrome():
    """Linux 上叫 google-chrome / chromium；Mac 上在 /Applications 里。WX_CHROME 可覆盖。"""
    cands = [os.environ.get('WX_CHROME'), shutil.which('google-chrome'), shutil.which('google-chrome-stable'),
             shutil.which('chromium'), shutil.which('chromium-browser'),
             '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
             os.path.expanduser('~/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')]
    cands += [os.path.join(os.environ[k], 'Google', 'Chrome', 'Application', 'chrome.exe')
              for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA') if os.environ.get(k)]      # Windows
    for c in cands:
        if c and os.path.exists(c):
            return c
    raise SystemExit('找不到 Chrome：请安装 Google Chrome，或用环境变量 WX_CHROME 指定可执行文件路径')


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


class CDP:
    """最小可用的 WebSocket 客户端，只够驱动 Chrome DevTools Protocol。"""

    def __init__(self, ws_url):
        host_port, path = ws_url[len('ws://'):].split('/', 1)
        host, port = host_port.split(':')
        self.s = socket.create_connection((host, int(port)), timeout=10)
        self.s.settimeout(120)                                           # 单帧最多等 2 分钟
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall((f'GET /{path} HTTP/1.1\r\nHost: {host_port}\r\nUpgrade: websocket\r\n'
                        f'Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n').encode())
        buf = b''
        while b'\r\n\r\n' not in buf:
            chunk = self.s.recv(4096)
            if not chunk:
                raise ConnectionError('Chrome 调试连接握手失败')
            buf += chunk
        self.rest = buf.split(b'\r\n\r\n', 1)[1]
        self.n = 0
        self.errors = []                                                 # 页面自己抛出的异常（Runtime.enable 之后收集）

    def _read(self, n):
        while len(self.rest) < n:
            chunk = self.s.recv(1 << 20)
            if not chunk:
                raise ConnectionError('Chrome 调试连接已断开')
            self.rest += chunk
        out, self.rest = self.rest[:n], self.rest[n:]
        return out

    def _send(self, text):
        data = text.encode()
        head = bytearray([0x81])
        ln = len(data)
        if ln < 126:
            head.append(0x80 | ln)
        elif ln < 65536:
            head.append(0x80 | 126); head += struct.pack('>H', ln)
        else:
            head.append(0x80 | 127); head += struct.pack('>Q', ln)
        mask = os.urandom(4)
        self.s.sendall(bytes(head) + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def _recv(self):
        msg = b''
        while True:
            b1, b2 = self._read(2)
            ln = b2 & 0x7F
            if ln == 126:
                ln = struct.unpack('>H', self._read(2))[0]
            elif ln == 127:
                ln = struct.unpack('>Q', self._read(8))[0]
            msg += self._read(ln)
            if b1 & 0x80:
                return msg.decode()

    def call(self, method, **params):
        self.n += 1
        self._send(json.dumps({'id': self.n, 'method': method, 'params': params}))
        while True:
            r = json.loads(self._recv())
            if r.get('method') == 'Runtime.exceptionThrown':
                d = r['params']['exceptionDetails']
                self.errors.append(d.get('exception', {}).get('description') or d.get('text', ''))
            if r.get('id') == self.n:
                if 'error' in r:
                    raise RuntimeError(r['error'])
                return r.get('result', {})

    def val(self, expr):
        r = self.call('Runtime.evaluate', expression=expr, returnByValue=True, awaitPromise=True)
        if 'exceptionDetails' in r:
            raise RuntimeError(f'页面报错：{expr} → ' + r['exceptionDetails'].get('exception', {}).get('description', '')[:400])
        return r['result'].get('value')


class Browser:
    """无头 Chrome + 一个打开了页面的标签。用 with 语句，退出时一定关掉进程、删掉临时配置。check.py 也用它。"""

    def __init__(self, page_url):
        self.proc, self.cdp = None, None
        self.prof = tempfile.mkdtemp(prefix='wx-chrome-')
        try:
            chrome, self.port = find_chrome(), free_port()
            self.proc = subprocess.Popen([
                chrome, '--headless=new', f'--remote-debugging-port={self.port}', f'--user-data-dir={self.prof}',
                '--no-first-run', '--hide-scrollbars', '--force-device-scale-factor=1', f'--window-size={W},{H}',
                '--allow-file-access-from-files', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                start_new_session=True)                                  # 自成一个进程组，关闭时连子进程一起结束
            page = None
            for _ in range(100):
                if self.proc.poll() is not None:
                    raise RuntimeError('Chrome 启动后立即退出了')
                try:
                    tabs = json.load(urllib.request.urlopen(f'http://127.0.0.1:{self.port}/json', timeout=2))
                    page = next((t for t in tabs if t['type'] == 'page'), None)
                    if page:
                        break
                except Exception:
                    pass
                time.sleep(0.2)
            if not page:
                raise RuntimeError('等不到 Chrome 的页面（20 秒）')
            self.cdp = CDP(page['webSocketDebuggerUrl'])
            self.cdp.call('Emulation.setDeviceMetricsOverride', width=W, height=H, deviceScaleFactor=1, mobile=False)
            self.cdp.call('Page.enable')
            self.cdp.call('Runtime.enable')
            self.cdp.call('Page.navigate', url=page_url)
            for _ in range(450):                          # 帧序列 / 大贴图多的页面在挂载盘上可能要加载十几秒，给到 45 秒
                try:
                    if self.cdp.val('document.readyState==="complete" && typeof window.seek==="function"'):
                        break
                    if self.cdp.errors and self.cdp.val('document.readyState==="complete"'):
                        raise SystemExit('页面报错，没有画面可导出：\n' + self.cdp.errors[0][:600])   # 脚本已经中断，再等也不会就绪
                except RuntimeError:
                    pass
                time.sleep(0.1)
            else:
                why = ('\n页面报错：' + self.cdp.errors[-1][:600]) if self.cdp.errors else ''
                raise RuntimeError(f'页面 45 秒内没有就绪（没有 window.seek）：{page_url}{why}')
            self.cdp.val('document.fonts.ready.then(()=>true)')
            # 图片（天空贴图等）加载完不等于解码完：先全部解码，首帧才不会截到空白；data-seq 的帧序列图太多，留给绘制时同步解码
            self.cdp.val('Promise.all(Array.from(document.images).filter(i=>!i.dataset.seq)'
                         '.map(i=>i.decode().catch(()=>0))).then(()=>true)')
            lost = self.cdp.val('Array.from(document.images).filter(i=>i.getAttribute("src")&&!i.naturalWidth).map(i=>i.getAttribute("src"))')
            if lost:                                      # 图缺了页面不会报错，只会悄悄变成空白
                raise SystemExit(f'有 {len(lost)} 张图片打不开（文件不存在或已损坏）：\n  ' + '\n  '.join(lost[:12]))
        except BaseException:
            self.close()
            raise

    def close(self):
        asked = False
        if self.cdp is not None:
            try:
                self.cdp.s.settimeout(5)
                self.cdp.call('Browser.close')                # 先请 Chrome 正常退出，让子进程把收尾的写入做完
                asked = True
            except Exception:
                pass
            try:
                self.cdp.s.close()
            except OSError:
                pass
            self.cdp = None
        if self.proc is not None:
            try:
                if not asked:
                    self.proc.terminate()
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(timeout=10)
            try:                                              # 主进程退了，网络 / GPU 子进程可能还在；整组结束
                if hasattr(os, 'killpg'):
                    os.killpg(self.proc.pid, signal.SIGKILL)  # Windows 没有进程组信号，上面的 Browser.close 已经让它自己退出
            except (ProcessLookupError, PermissionError):
                pass
        for _ in range(10):                                   # 子进程最后一笔写入可能晚到，删到确实删干净为止
            shutil.rmtree(self.prof, ignore_errors=True)
            if not os.path.exists(self.prof):
                break
            time.sleep(0.2)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


def shot(cdp, t, fmt='jpeg'):
    """画第 t 秒并截图。页面这一帧报错就直接中止，不把画了一半的画面编进成片。"""
    r = cdp.call('Runtime.evaluate', expression=f'seek({t})')
    if 'exceptionDetails' in r:
        raise RuntimeError(f'第 {t:.3f} 秒画面报错：' + r['exceptionDetails'].get('exception', {}).get('description', '')[:400])
    kw = {'format': fmt, 'clip': {'x': 0, 'y': 0, 'width': W, 'height': H, 'scale': 1}}
    if fmt == 'jpeg':
        kw['quality'] = 95
    return base64.b64decode(cdp.call('Page.captureScreenshot', **kw)['data'])


def probe_duration(path, stream='v'):
    """从文件实测某一路流的时长；测量本身失败返回 None（不拿报错前的半截输出当结果）。"""
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', f'{stream}:0', '-show_entries', 'stream=duration',
                        '-of', 'csv=p=0', path], capture_output=True, text=True)
    m = re.search(r'\d+(?:\.\d+)?', r.stdout)     # 视频流的输出末尾可能多一个空字段（如 "60.000000,"）
    return float(m.group(0)) if r.returncode == 0 and m else None


def loudness(path):
    """从成品文件实测综合响度（LUFS）和真峰值（dBTP）；测量失败返回 None。静音时真峰值是 -inf。"""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-vn', '-f', 'null', '-'],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return None, None
    lufs = re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', r.stderr)
    peak = re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', r.stderr)
    return (float(lufs[-1]) if lufs else None), (float(peak[-1]) if peak else None)


def capture():
    with Browser(PAGE) as b:
        cdp = b.cdp
        dur, cues = cdp.val('window.DURATION'), cdp.val('window.CUES')
        music, beds = cdp.val('window.MUSIC'), cdp.val('window.BEDS') or []
        if AUDIO_ONLY:
            return dur, cues, music, beds
        if not NO_COVER:   # 第 0 帧就是封面（也是微信聊天里的预览图）；先写临时文件，成片验收合格才发布
            open(COVER_TMP, 'wb').write(shot(cdp, 0, 'png'))
        frames = int(round(dur * FPS))
        tmp = SILENT + f'.{os.getpid()}.part.mp4'                       # 按进程区分，同时导出两次也不会写同一个临时文件
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS),
                               '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
                               '-preset', 'medium', tmp], stdin=subprocess.PIPE)
        try:
            for i in range(frames):
                ff.stdin.write(shot(cdp, i / FPS))
                if i % (FPS * 5) == 0:
                    print(f'画面 {i}/{frames}', flush=True)
        finally:
            ff.stdin.close()
            code = ff.wait()
        if code != 0:
            raise SystemExit(f'画面编码失败（ffmpeg 退出码 {code}）')
        os.replace(tmp, SILENT)                                          # 完整成功后才替换可复用的中间文件
        return dur, cues, music, beds


def music_track(music):
    """按 film.html 的 MUSIC 段落生成整片配乐；段落和 gen_music.py 都没变才复用缓存。"""
    sec = {k: v for k, v in music.items() if k != 'gain'}
    gen = os.path.join(ROOT, 'tools', 'gen_music.py')                  # 只改了编曲代码、没改段落时也要重新生成
    key = hashlib.md5(json.dumps(sec, sort_keys=True).encode() + open(gen, 'rb').read()).hexdigest()[:10]
    path = os.path.join(WORK, f'music_{key}.wav')
    if not os.path.exists(path):
        print('生成配乐（约 1 分钟）…', flush=True)
        r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'gen_music.py'),
                            '--sections', json.dumps(sec), '--out', path])
        if r.returncode != 0:
            raise SystemExit('配乐没生成出来（原因见上方），检查 film.html 里的 music 段落')
    return path


def mix(dur, cues, music, beds):
    audio = os.path.join(ROOT, 'audio')
    args, chains, labels = [], [], []
    n = 1                                    # 0 号输入是无声视频
    if music and not SFX_ONLY:
        args += ['-i', music_track(music)]
        chains.append(f'[{n}:a]atrim=0:{dur},asetpts=PTS-STARTPTS,volume={music.get("gain", 0.5)}[m]')
        labels.append('[m]'); n += 1
    for k, (name, start, end, vol) in enumerate(beds if not SFX_ONLY else []):
        args += ['-stream_loop', '-1', '-i', os.path.join(audio, f'{name}.wav')]   # 背景声比素材长时循环
        ln = end - start
        if not ln > 0:
            raise SystemExit(f'背景声 {name} 的起止不对：{start}–{end}')
        fi, fo = min(0.3, ln / 3), min(0.5, ln / 3)                     # 背景声很短时淡入淡出按比例缩短，不改变它的长度
        chains.append(f'[{n}:a]atrim=0:{ln},asetpts=PTS-STARTPTS,volume={vol},'
                      f'afade=t=in:d={fi:.3f},afade=t=out:st={ln - fo:.3f}:d={fo:.3f},adelay={int(start * 1000)}:all=1[b{k}]')
        labels.append(f'[b{k}]'); n += 1
    missing = sorted({c[1] for c in cues if not os.path.exists(os.path.join(audio, f'{c[1]}.wav'))})
    if missing:
        raise SystemExit(f'音效文件不存在：{missing}（应在 audio/ 下）')
    for k, (t, name, vol) in enumerate(cues):
        args += ['-i', os.path.join(audio, f'{name}.wav')]
        chains.append(f'[{n}:a]volume={vol},adelay={int(t * 1000)}:all=1[c{k}]')
        labels.append(f'[c{k}]'); n += 1
    if not labels:                           # 没配乐也没音效：给一条静音
        args += ['-f', 'lavfi', '-i', f'anullsrc=r=48000:cl=stereo:d={dur}']
        chains.append(f'[{n}:a]anull[s]'); labels.append('[s]'); n += 1
    raw = os.path.join(WORK, f'mix_{os.getpid()}.wav')                  # 每次导出一份，不和别的导出共用
    tmp = OUT + f'.{os.getpid()}.part.mp4'
    try:
        # apad + atrim：音轨补齐到画面长度（否则音效先结束时，封装会把片尾画面截掉）
        graph = ';'.join(chains) + ';' + ''.join(labels) + \
            f'amix=inputs={len(labels)}:normalize=0:duration=longest,apad=whole_dur={dur},atrim=0:{dur},alimiter=limit=0.95[aout]'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', SILENT, *args, '-filter_complex', graph,
                        '-map', '[aout]', '-ar', '48000', '-ac', '2', raw], check=True)
        # 两遍响度标准化：先测，再按测量值线性调整到 -14 LUFS
        r = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', f'loudnorm=I={LUFS}:TP={TP}:LRA=11:print_format=json',
                            '-f', 'null', '-'], capture_output=True, text=True)
        mm = re.search(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr, re.S)
        if r.returncode != 0 or not mm:
            raise SystemExit('响度测量失败：\n' + r.stderr[-800:])
        m = json.loads(mm.group(0))
        silent = not math.isfinite(float(m['input_i'])) or float(m['input_i']) < -70      # 没配乐也没音效：整条静音
        if silent:
            ln = 'anull'                       # 静音没法也不需要做响度标准化
        else:
            ln = (f'loudnorm=I={LUFS}:TP={TP}:LRA=11:measured_I={m["input_i"]}:measured_TP={m["input_tp"]}:'
                  f'measured_LRA={m["input_lra"]}:measured_thresh={m["input_thresh"]}:offset={m["target_offset"]}:linear=true,'
                  f'aresample=192000,alimiter=limit=0.79:level=false,aresample=48000')   # 响度拉高后再限幅一次；在 192k 下限幅 ≈ 按真峰值限幅，编码后不容易过冲
        # AAC 编码会让尖锐的瞬态（盖章、冲击）过冲 1–2 dB，编码前限幅管不住；
        # 所以以成品实测为准：超了多少就整体降多少，只重编音频（画面直接复制），最多 3 轮
        gain = 0.0                             # 始终等于当前 tmp 实际用的衰减
        for attempt in range(3):
            af = ln + (f',volume={gain:.2f}dB' if gain else '')
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', SILENT, '-i', raw, '-map', '0:v', '-map', '1:a',
                            '-c:v', 'copy', '-af', af, '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', tmp], check=True)
            lufs, peak = loudness(tmp)
            if peak is None or peak <= TP_OK or attempt == 2:
                break
            gain -= peak - TP + 0.2
        # 验收：在临时文件上测时长、响度、真峰值，合格才发布
        vdur, adur = probe_duration(tmp, 'v'), probe_duration(tmp, 'a')
        warn = []
        if vdur is None or abs(vdur - dur) > 0.1:
            warn.append(f'画面时长 {vdur} 与片长 {dur} 不一致')
        if adur is None or abs(adur - dur) > 0.15:
            warn.append(f'音频时长 {adur} 与片长 {dur} 不一致')
        if lufs is None or peak is None:
            warn.append('响度 / 真峰值没测出来')
        elif not silent:
            if peak > TP_OK:
                warn.append(f'真峰值 {peak} dBTP 超过合格线 {TP_OK}')
            if not SFX_ONLY and abs(lufs - LUFS) > 1.0:
                warn.append(f'响度 {lufs} LUFS 偏离目标 {LUFS} 超过 1 dB')
        note = (f'（瞬态编码过冲，已整体降 {-gain:.1f} dB）' if gain else '') + ('（整条静音，不做响度校正）' if silent else '') \
            + ('（纯音效素材轨，响度不强求 -14）' if SFX_ONLY else '')
        cover = not (NO_COVER or AUDIO_ONLY) and os.path.exists(COVER_TMP)
        if warn:
            stem = os.path.splitext(OUT)[0]
            os.replace(tmp, stem + '_未通过.mp4')
            if cover:
                os.replace(COVER_TMP, stem + '_未通过_封面.png')
            print(f'⚠ 未通过验收，{os.path.basename(OUT)} 没有被覆盖；这次的结果另存为 {stem}_未通过.mp4')
            print(f'  画面 {vdur}s  音频 {adur}s  响度 {lufs} LUFS  真峰值 {peak} dBTP{note}')
            print('  需要处理：' + '；'.join(warn))
            sys.exit(2)
        os.replace(tmp, OUT)
        if cover:
            os.replace(COVER_TMP, COVER)
        print(f'完成 → {OUT}')
        print(f'  画面 {vdur}s  音频 {adur}s  响度 {lufs} LUFS  真峰值 {peak} dBTP{note}'
              + (f'\n  封面 → {COVER}' if cover else ''))
    finally:
        for f in (raw, tmp, COVER_TMP):
            if os.path.exists(f):
                os.remove(f)


if __name__ == '__main__':
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    if AUDIO_ONLY and not os.path.exists(SILENT):
        raise SystemExit(f'还没有 {os.path.basename(OUT)} 的画面中间文件：先完整导出一次；导出时带过 --out 的，这里也要带同一个 --out')
    try:
        mix(*capture())
    finally:
        if os.path.exists(COVER_TMP):          # 画面截到一半失败时，不留下半成品封面
            os.remove(COVER_TMP)
