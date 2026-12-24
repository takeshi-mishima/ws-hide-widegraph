"""
ws_hide_widegraph.pyw
WS (WSJT-X) のワイドグラフのボタンだけをタスクバーから消す常駐スクリプト。
MSK144 などで表示される Fast Graph にも対応(以下、まとめてワイドグラフと呼ぶ)。
WS のアイコンを1クリックすれば、必ずメインウインドウが前面に来るようになる。

使い方:
  python ws_hide_widegraph.pyw --test   10秒間だけ消して元に戻す(動作テスト)
  ws_hide_widegraph.pyw をダブルクリック   常駐開始(画面は出ない)
  python ws_hide_widegraph.pyw --stop   常駐を終了し、ボタンを元に戻す

WS 本体とその設定には触らない。追加ライブラリ不要(標準の Python のみ)。
"""
import ctypes
import os
import sys
import time
import uuid
from ctypes import wintypes

# ---- 設定 -------------------------------------------------------------
PROCESS_NAMES = {"ws.exe", "wsjtx.exe"}   # 対象プロセス(小文字)
TITLE_SUFFIXES = (" - Wide Graph", " - Fast Graph")  # 対象ウインドウのタイトル末尾
INTERVAL_SEC = 2                          # 確認間隔(秒)
# -----------------------------------------------------------------------

EVENT_NAME = "ws_hide_widegraph_stop"
ERROR_ALREADY_EXISTS = 183
EVENT_MODIFY_STATE = 0x0002
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
CLSCTX_INPROC_SERVER = 1
WAIT_TIMEOUT = 0x102

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
ole32 = ctypes.OleDLL("ole32")  # 失敗の HRESULT は OSError になる

WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetWindowThreadProcessId.argtypes = [
    wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.QueryFullProcessImageNameW.argtypes = [
    wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
    ctypes.POINTER(wintypes.DWORD)]
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.CreateEventW.argtypes = [
    ctypes.c_void_p, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR]
kernel32.CreateEventW.restype = wintypes.HANDLE
kernel32.OpenEventW.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR]
kernel32.OpenEventW.restype = wintypes.HANDLE
kernel32.SetEvent.argtypes = [wintypes.HANDLE]
kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
kernel32.WaitForSingleObject.restype = wintypes.DWORD
ole32.CoInitialize.argtypes = [ctypes.c_void_p]
ole32.CoCreateInstance.argtypes = [
    ctypes.c_char_p, ctypes.c_void_p, wintypes.DWORD, ctypes.c_char_p,
    ctypes.POINTER(ctypes.c_void_p)]

CLSID_TaskbarList = uuid.UUID("56FDF344-FD6D-11d0-958A-006097C9A090").bytes_le
IID_ITaskbarList = uuid.UUID("56FDF342-FD6D-11d0-958A-006097C9A090").bytes_le

# ITaskbarList の関数の並び順(vtable の番号)
RELEASE, HR_INIT, ADD_TAB, DELETE_TAB = 2, 3, 4, 5


def process_name(hwnd):
    """ウインドウを持つプロセスの exe 名(小文字)。取得できなければ空文字。"""
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    handle = kernel32.OpenProcess(
        PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
    if not handle:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(1024)
        size = wintypes.DWORD(len(buf))
        if not kernel32.QueryFullProcessImageNameW(
                handle, 0, buf, ctypes.byref(size)):
            return ""
        return os.path.basename(buf.value).lower()
    finally:
        kernel32.CloseHandle(handle)


def find_wide_graphs():
    """表示中のワイドグラフを [(hwnd, タイトル), ...] で返す。"""
    found = []

    def callback(hwnd, _):
        if user32.IsWindowVisible(hwnd):
            buf = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(hwnd, buf, len(buf))
            if (buf.value.endswith(TITLE_SUFFIXES)
                    and process_name(hwnd) in PROCESS_NAMES):
                found.append((hwnd, buf.value))
        return True

    user32.EnumWindows(WNDENUMPROC(callback), 0)
    return found


def com_call(obj, index, *args):
    """COM の関数を vtable の番号で呼ぶ。"""
    vtable = ctypes.cast(
        obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
    restype = ctypes.c_ulong if index == RELEASE else ctypes.HRESULT
    proto = ctypes.WINFUNCTYPE(
        restype, ctypes.c_void_p, *([wintypes.HWND] * len(args)))
    return proto(vtable[index])(obj, *args)


def set_taskbar_button(windows, show):
    """windows のタスクバーボタンを表示(show=True)または消去する。"""
    if not windows:
        return
    # エクスプローラー再起動後も確実に効くよう、毎回作り直す
    taskbar = ctypes.c_void_p()
    ole32.CoCreateInstance(
        CLSID_TaskbarList, None, CLSCTX_INPROC_SERVER, IID_ITaskbarList,
        ctypes.byref(taskbar))
    try:
        com_call(taskbar, HR_INIT)
        for hwnd, _ in windows:
            com_call(taskbar, ADD_TAB if show else DELETE_TAB, hwnd)
    finally:
        com_call(taskbar, RELEASE)


def run_test():
    windows = find_wide_graphs()
    if not windows:
        print("ワイドグラフが見つかりません。WS を起動してから実行してください。")
        return 1
    for _, title in windows:
        print("対象:", title)
    print("10秒間、タスクバーから消します。WS のアイコンをクリックしてみてください。")
    try:
        set_taskbar_button(windows, show=False)
        time.sleep(10)
    finally:
        set_taskbar_button(windows, show=True)
    print("元に戻しました。")
    return 0


def run_stop():
    event = kernel32.OpenEventW(EVENT_MODIFY_STATE, False, EVENT_NAME)
    if not event:
        print("常駐していません。")
        return 1
    kernel32.SetEvent(event)
    kernel32.CloseHandle(event)
    print("終了を指示しました。ボタンは数秒以内に元に戻ります。")
    return 0


def run_resident():
    # 終了指示用のイベント。二重起動の検出も兼ねる
    event = kernel32.CreateEventW(None, True, False, EVENT_NAME)
    if not event:
        raise ctypes.WinError(ctypes.get_last_error())
    if ctypes.get_last_error() == ERROR_ALREADY_EXISTS:
        print("すでに常駐しています。")
        return 1
    try:
        while True:
            try:
                set_taskbar_button(find_wide_graphs(), show=False)
            except OSError as e:
                # エクスプローラー再起動中など。次の周期でやり直す
                print("一時的なエラー:", e)
            if kernel32.WaitForSingleObject(
                    event, INTERVAL_SEC * 1000) != WAIT_TIMEOUT:
                break
    except KeyboardInterrupt:
        pass
    finally:
        set_taskbar_button(find_wide_graphs(), show=True)
    return 0


def main():
    args = sys.argv[1:]
    if args == ["--stop"]:
        return run_stop()
    if args not in ([], ["--test"]):
        print(__doc__)
        return 2
    ole32.CoInitialize(None)
    return run_test() if args else run_resident()


if __name__ == "__main__":
    sys.exit(main())
