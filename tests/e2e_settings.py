# -*- coding: utf-8 -*-
"""真实鼠标 E2E：设置窗改限时（空闲 + 计时中两种场景）"""
import os, sys, time, ctypes
from ctypes import wintypes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uitest as U

u = U.u
INPUT_MOUSE, INPUT_KEYBOARD = 0, 1
class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", ctypes.c_long), ("dy", ctypes.c_long), ("mouseData", ctypes.c_ulong),
                ("dwFlags", ctypes.c_ulong), ("time", ctypes.c_ulong), ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))]
class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", ctypes.c_ushort), ("wScan", ctypes.c_ushort), ("dwFlags", ctypes.c_ulong),
                ("time", ctypes.c_ulong), ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))]
class INPUTUNION(ctypes.Union):
    _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT)]
class INPUT(ctypes.Structure):
    _fields_ = [("type", ctypes.c_ulong), ("u", INPUTUNION)]

def send_key(vk, up=False, ctrl=False):
    inp = INPUT(type=INPUT_KEYBOARD, u=INPUTUNION(ki=KEYBDINPUT(vk, 0, 0, 0, None)))
    if ctrl:
        c = INPUT(type=INPUT_KEYBOARD, u=INPUTUNION(ki=KEYBDINPUT(0x11, 0, 0, 0, None)))
        u.SendInput(1, ctypes.byref(c), ctypes.sizeof(INPUT))
    u.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
    if ctrl:
        c.u.ki.dwFlags = 2
        u.SendInput(1, ctypes.byref(c), ctypes.sizeof(INPUT))

def move(x, y):
    for _ in range(6):
        u.SetCursorPos(x, y)
        time.sleep(0.15)
        pt = wintypes.POINT()
        u.GetCursorPos(ctypes.byref(pt))
        if abs(pt.x - x) <= 2 and abs(pt.y - y) <= 2:
            return True
        time.sleep(0.2)
    return False


def btn_pos(l, t, r, b, row):
    # 按钮列：右缘纵向三排（上关闭/中配置/下关于），从窗口尺寸反推
    w = r - l
    hgt = b - t
    pts = w / 200.0          # CW = 200 逻辑
    bh = round(18 * pts)
    g = round((hgt - 3 * bh) / 4)
    if row == "exit":
        ty = g + bh // 2
    elif row == "set":
        ty = 2 * g + bh + bh // 2
    else:
        ty = 3 * g + 2 * bh + bh // 2
    xl = w - round(28 * pts)
    xr = w - round(6 * pts)
    return l + (xl + xr) // 2, t + ty

def click(x, y):
    move(x, y)
    inp = INPUT(type=INPUT_MOUSE, u=INPUTUNION(mi=MOUSEINPUT(0, 0, 0, 0x0002, 0, None)))
    u.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
    time.sleep(0.05)
    inp.u.mi.dwFlags = 0x0004
    u.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))

def rect(h):
    r = wintypes.RECT()
    u.GetWindowRect(h, ctypes.byref(r))
    return r.left, r.top, r.right, r.bottom

def type_text(s):
    for ch in s:
        if ch.isdigit():
            send_key(ord(ch))
        else:
            send_key(ord(ch))
        time.sleep(0.05)

def child_rects(hwnd):
    out = []
    def cb(h, _):
        n = u.GetWindowTextLengthW(h)
        buf = ctypes.create_unicode_buffer(n + 2)
        u.GetWindowTextW(h, buf, n + 2)
        cls = ctypes.create_unicode_buffer(64)
        u.GetClassNameW(h, cls, 64)
        out.append((cls.value, buf.value, rect(h)))
        return True
    u.EnumChildWindows(hwnd, ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)(cb), 0)
    return out

def title(h):
    n = u.GetWindowTextLengthW(h)
    buf = ctypes.create_unicode_buffer(n + 2)
    u.GetWindowTextW(h, buf, n + 2)
    return buf.value

results = []
def chk(name, ok, note=""):
    results.append((name, ok, str(note)))
    print(("PASS " if ok else "FAIL ") + name + (("  | " + str(note)) if note else ""))

# 用测试隔离 ini（showWindowClasses 不匹配）——避免用户放映导致 PollShow 自动开始干扰断言
U.write_ini()
U.launch()
card = U.wait_until(lambda: U.one("PPT沙漏-计时"))
if not card:
    chk("E2E 卡片出现", False); U.kill_exe(); sys.exit(1)
h = card[0]
l, t, r, b = rect(h)
cx, cy = (l + r) // 2, (t + b) // 2

# 悬停 → ⚙ 按钮（ptS=1：客户区 146..168, 5..29）
u.SetCursorPos(cx, cy)
time.sleep(0.5)
click(*btn_pos(l, t, r, b, "set"))
st = U.wait_until(lambda: U.one("PPT沙漏-设置"), 6)
chk("E2E 悬停⚙打开设置窗", bool(st))
if not st:
    U.kill_exe(); sys.exit(1)
sh = st[0]
ctrls = child_rects(sh)
edits = [c for c in ctrls if c[0] == "Edit"]
btns = [c for c in ctrls if c[0] == "Button" and "保存" in c[1]]
print("edits:", [e[1] for e in edits], "save btns:", [b[1] for b in btns])
chk("E2E 设置窗控件枚举(5编辑+保存)", len(edits) == 5 and len(btns) == 1, f"edits={len(edits)} btns={len(btns)}")

def set_limit_and_save(val):
    el, et, er, eb = edits[0][2]
    click((el + er) // 2, (et + eb) // 2)
    time.sleep(0.3)
    send_key(0x41, ctrl=True)   # Ctrl+A
    time.sleep(0.1)
    type_text(str(val))
    time.sleep(0.2)
    bl, bt_, br, bb = btns[0][2]
    click((bl + br) // 2, (bt_ + bb) // 2)
    time.sleep(0.8)

# 场景1：空闲时改限时 → 立即生效
set_limit_and_save(7)
t1 = title(h)
chk("E2E 空闲改限时7→卡片07:00", "07:00" in t1, t1)
ini = U.read_ini()
chk("E2E ini LimitMin=7", "LimitMin=7" in ini, [ln for ln in ini.splitlines() if "LimitMin" in ln])

# 场景2：计时中改限时 → 立即重置生效（本次修复点）
send_key(0x7B)  # F12 启动
time.sleep(1.6)
t2 = title(h)
chk("E2E F12 启动(从07:00)", "10:00" not in t2 and "07:00" not in t2, t2)
# 重新打开设置窗
u.SetCursorPos(cx, cy)
time.sleep(0.5)
click(*btn_pos(l, t, r, b, "set"))
st2 = U.wait_until(lambda: U.one("PPT沙漏-设置"), 6)
chk("E2E 计时中重开设置窗", bool(st2))
if st2:
    sh2 = st2[0]
    ctrls2 = child_rects(sh2)
    edits2 = [c for c in ctrls2 if c[0] == "Edit"]
    btns2 = [c for c in ctrls2 if c[0] == "Button" and "保存" in c[1]]
    el, et, er, eb = edits2[0][2]
    click((el + er) // 2, (et + eb) // 2)
    time.sleep(0.3)
    send_key(0x41, ctrl=True)
    time.sleep(0.1)
    type_text("3")
    time.sleep(0.2)
    bl, bt_, br, bb = btns2[0][2]
    click((bl + br) // 2, (bt_ + bb) // 2)
    time.sleep(1.0)
    import re
    t3 = title(h)
    chk("E2E 计时中改限时3→立即重置倒计时", bool(re.match(r"^PPT沙漏-计时 0[23]:", t3)), t3)
    ini2 = U.read_ini()
    chk("E2E ini LimitMin=3", "LimitMin=3" in ini2, [ln for ln in ini2.splitlines() if "LimitMin" in ln])
    # 双击停止复位
    u.SetCursorPos(cx, cy)
    time.sleep(0.3)
    click(cx, cy); time.sleep(0.08); click(cx, cy)
    time.sleep(1.2)
    chk("E2E 双击停止回 03:00", "03:00" in title(h), title(h))

# ---- 场景3/4：参数校验（真实鼠标 + 真实弹窗） ----
def find_dialog():
    res = []
    def cb(hw, _):
        buf = ctypes.create_unicode_buffer(64)
        u.GetClassNameW(hw, buf, 64)
        if buf.value == "#32770" and u.IsWindowVisible(hw):
            res.append(hw)
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)(cb), 0)
    return res[0] if res else None

def click_dialog_ok(dlg):
    oks = [c for c in child_rects(dlg) if c[0] == "Button"]
    if oks:
        bl, bt_, br, bb = oks[0][2]
        click((bl + br) // 2, (bt_ + bb) // 2)
        time.sleep(0.8)

# 重新打开设置窗
u.SetCursorPos(cx, cy)
time.sleep(0.5)
click(*btn_pos(l, t, r, b, "set"))
st3 = U.wait_until(lambda: U.one("PPT沙漏-设置"), 6)
chk("E2E 校验场景重开设置窗", bool(st3))
if st3:
    sh3 = st3[0]
    ctrls3 = child_rects(sh3)
    edits3 = [c for c in ctrls3 if c[0] == "Edit"]
    btns3 = [c for c in ctrls3 if c[0] == "Button" and "保存" in c[1]]
    # 场景3：预铃 5 ≥ 限时 3
    el, et, er, eb = edits3[1][2]   # 预铃 Edit
    click((el + er) // 2, (et + eb) // 2)
    time.sleep(0.3)
    send_key(0x41, ctrl=True); time.sleep(0.1)
    type_text("5")
    time.sleep(0.2)
    bl, bt_, br, bb = btns3[0][2]
    click((bl + br) // 2, (bt_ + bb) // 2)
    time.sleep(1.2)
    d1 = find_dialog()
    chk("E2E 预铃≥限时弹出报错", bool(d1))
    if d1:
        click_dialog_ok(d1)
    st4 = U.one("PPT沙漏-设置")
    chk("E2E 预铃超限保存被拒(窗仍开)", bool(st4 and st4[2]))
    ini3 = U.read_ini()
    chk("E2E ini PreAlarm 未被污染", "PreAlarm=5" not in ini3, [ln for ln in ini3.splitlines() if "PreAlarm" in ln])
    # 场景4：预铃声音文件不存在
    el, et, er, eb = edits3[2][2]   # 预铃声音 Edit
    click((el + er) // 2, (et + eb) // 2)
    time.sleep(0.3)
    send_key(0x41, ctrl=True); time.sleep(0.1)
    type_text(r"D:\不存在的铃声.wav")
    time.sleep(0.2)
    bl, bt_, br, bb = btns3[0][2]
    click((bl + br) // 2, (bt_ + bb) // 2)
    time.sleep(1.2)
    d2 = find_dialog()
    chk("E2E 声音不存在弹出报错", bool(d2))
    if d2:
        click_dialog_ok(d2)
    st5 = U.one("PPT沙漏-设置")
    chk("E2E 声音不存在保存被拒", bool(st5 and st5[2]))

U.kill_exe()
U.write_prod_ini()
npass = sum(1 for _, ok, _ in results if ok)
print(f"\nE2E-settings: {npass}/{len(results)} 项通过")
