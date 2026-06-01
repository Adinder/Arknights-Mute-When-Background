"""
明日方舟 — 非前台自动静音
切换到其他窗口时自动静音 Arknights，切回来时自动恢复声音

依赖安装：
    pip install pycaw psutil comtypes

直接双击运行，或在终端执行：
    python arknights_mute.py
"""

import time
import ctypes
import sys
import os
import psutil
from comtypes import CLSCTX_ALL

try:
    from pycaw.pycaw import AudioUtilities, ISimpleAudioVolume
except ImportError:
    print("❌ 缺少依赖，请先执行：pip install pycaw psutil comtypes")
    input("按 Enter 退出...")
    sys.exit(1)

# ── 目标进程 ──────────────────────────────────────────
TARGET_PROCESS = "Arknights"   # 匹配 Arknights.exe
# ─────────────────────────────────────────────────────

user32 = ctypes.windll.user32


def get_foreground_pid() -> int:
    """获取当前前台窗口的进程 PID"""
    hwnd = user32.GetForegroundWindow()
    pid = ctypes.c_ulong(0)
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return pid.value


def get_target_pids(process_name: str) -> list[int]:
    """查找所有匹配的目标进程 PID"""
    pids = []
    for proc in psutil.process_iter(["pid", "name"]):
        name = proc.info["name"] or ""
        if name.lower().startswith(process_name.lower()):
            pids.append(proc.info["pid"])
    return pids


def set_mute(process_name: str, mute: bool) -> bool:
    """
    通过 Windows 音量合成器对目标进程静音/取消静音
    返回 True 表示操作成功
    """
    sessions = AudioUtilities.GetAllSessions()
    found = False
    for session in sessions:
        if session.Process is None:
            continue
        if session.Process.name().lower().startswith(process_name.lower()):
            try:
                volume = session._ctl.QueryInterface(ISimpleAudioVolume)
                volume.SetMute(mute, None)
                found = True
            except Exception:
                pass
    return found


def main():
    # 检查是否在 Windows 上运行
    if sys.platform != "win32":
        print("❌ 此脚本仅支持 Windows")
        sys.exit(1)

    banner = r"""
  _         _          _       _     _
 /_\  _ _ _| |___ _ _ (_)__ _| |_ _| |_ ___
/ _ \| '_/ /  ' \/ ' \| / _` | ' \  _(_-<
/_/ \_\_| \_\_||_/_||_|_\__, |_||_\__/__/
                         |___/  非前台自动静音
"""
    print(banner)
    print(f"  目标进程 : {TARGET_PROCESS}.exe")
    print("  检测间隔 : 500ms")
    print("  切换到其他窗口 → 🔇 静音")
    print("  切回明日方舟   → 🔊 恢复")
    print("\n  Ctrl+C 退出\n")
    print("─" * 45)

    last_muted: bool | None = None
    not_found_warned = False

    while True:
        try:
            fg_pid = get_foreground_pid()
            target_pids = get_target_pids(TARGET_PROCESS)

            if not target_pids:
                if not not_found_warned:
                    ts = time.strftime("%H:%M:%S")
                    print(f"[{ts}] 等待 Arknights.exe 启动...")
                    not_found_warned = True
                time.sleep(2)
                continue

            not_found_warned = False
            should_mute = fg_pid not in target_pids

            if should_mute != last_muted:
                ok = set_mute(TARGET_PROCESS, should_mute)
                ts = time.strftime("%H:%M:%S")
                if should_mute:
                    status = "🔇 静音   （切到其他窗口）"
                else:
                    status = "🔊 恢复   （明日方舟回到前台）"
                mark = "✓" if ok else "?"
                print(f"[{ts}] {mark} {status}")
                last_muted = should_mute

        except KeyboardInterrupt:
            print("\n\n  已退出，恢复 Arknights 音量...")
            set_mute(TARGET_PROCESS, False)
            print("  Bye o7")
            break
        except Exception as e:
            ts = time.strftime("%H:%M:%S")
            print(f"[{ts}] 错误: {e}")

        time.sleep(0.5)


if __name__ == "__main__":
    # 如果双击运行，保持窗口不关闭
    try:
        main()
    except Exception as e:
        print(f"\n意外错误: {e}")
    input("\n按 Enter 键退出...")
