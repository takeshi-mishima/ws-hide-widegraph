# ws-hide-widegraph

[English](#english)

WSJT-Xのワイドグラフのボタンだけを、Windowsのタスクバーから消す常駐スクリプトです。
タスクバーのアイコンを1クリックするだけで、メインウインドウが前面に来るようになります。

## 何が変わるか

WSJT-Xはメインウインドウとワイドグラフの2つのウインドウを持ちます。Windows 11のタスクバーの設定で「タスク バーのボタンをまとめラベルを非表示にする」が「常時」(初期設定)になっていると、タスクバーのアイコンをクリックしてもサムネイルが出るだけで、メインウインドウを出すにはもう1回クリックが必要です。

| | メインウインドウを前面に出す操作 |
|---|---|
| スクリプトなし | アイコンをクリック → サムネイルをクリック |
| このスクリプトの常駐中 | アイコンをクリック |

- ワイドグラフは画面に表示されたままです。消えるのはタスクバーのボタンだけです。
- MSK144などでワイドグラフの代わりに表示されるFast Graphにも対応しています。
- WSJT-X本体とその設定は変更しません。
- 常駐中にWSJT-Xを起動・再起動しても、自動で対応します。
- `--rig-name` で名前を分けて複数起動している場合も、アイコンは別々に表示され、それぞれ1クリックでメインウインドウが前面に来ます。

## 必要なもの

- Windows
- Python 3(追加ライブラリは不要)

動作確認済みの環境:

- Windows 11
- WSJT-X(`wsjtx.exe`)
- WS 3.2.1(`ws.exe`)

## 使い方

このページの「Code」→「Download ZIP」でダウンロードして展開します。必要なファイルは `ws_hide_widegraph.pyw` だけです。

### 1. テスト

WSJT-Xを起動した状態で、次を実行します。10秒間だけボタンを消して、元に戻します。

```bat
python ws_hide_widegraph.pyw --test
```

### 2. 常駐開始

`ws_hide_widegraph.pyw` をダブルクリックします。画面は何も出ません。

Windowsの起動時に自動で常駐させるには、`Win+R` で `shell:startup` を開き、このファイルのショートカットを置きます。

### 3. 終了

```bat
python ws_hide_widegraph.pyw --stop
```

ワイドグラフのボタンは数秒で元に戻ります。

## 制限

- タスクマネージャーで強制終了すると、ボタンは消えたままになります。スクリプトを起動し直してから `--stop` を実行するか、WSJT-Xを再起動すると戻ります。
- JTDXなどの派生ソフトでは動作を確認していません。

## うまく動かないとき

対象のウインドウは、exe名とタイトルの末尾で判別しています。お使いの環境で異なる場合は、スクリプト冒頭の設定を変更してください。

```python
PROCESS_NAMES = {"ws.exe", "wsjtx.exe"}   # 対象プロセス(小文字)
TITLE_SUFFIXES = (" - Wide Graph", " - Fast Graph")  # 対象ウインドウのタイトル末尾
INTERVAL_SEC = 2                          # 確認間隔(秒)
```

## ライセンス

[MIT License](LICENSE)

WSJT-X開発チームとは無関係の非公式ツールです。

---

## English

A small background script for Windows that removes only the WSJT-X Wide Graph button from the taskbar, so a single click on the taskbar icon brings the main window to the front.

### Why

WSJT-X has two windows, the main window and the Wide Graph. When the Windows 11 taskbar setting "Combine taskbar buttons and hide labels" is set to "Always" (the default), clicking the WSJT-X taskbar icon only shows thumbnails, and a second click is needed to reach the main window. With this script running, one click is enough.

- The Wide Graph stays on the screen. Only its taskbar button is removed.
- The Fast Graph, shown instead of the Wide Graph in modes such as MSK144, is handled too.
- WSJT-X and its settings are not modified.
- WSJT-X can be started or restarted while the script is running.
- Multiple instances started with different `--rig-name` values keep separate taskbar icons, and one click on each brings its main window to the front.

### Requirements

- Windows
- Python 3 (no additional packages)

Tested with:

- Windows 11
- WSJT-X (`wsjtx.exe`)
- WS 3.2.1 (`ws.exe`)

### Usage

Download the repository (Code > Download ZIP) and extract it. Only `ws_hide_widegraph.pyw` is needed.

Test it first, with WSJT-X running. This removes the button for 10 seconds, then restores it:

```bat
python ws_hide_widegraph.pyw --test
```

To start it, double-click `ws_hide_widegraph.pyw`. No window appears. To run it at logon, press `Win+R`, open `shell:startup`, and put a shortcut to the file there.

To stop it and restore the button:

```bat
python ws_hide_widegraph.pyw --stop
```

Messages shown by the script are in Japanese.

### Limitations

- If you kill the script from Task Manager, the button stays hidden. Start the script again and run `--stop`, or restart WSJT-X.
- Not tested with JTDX or other derivatives.

### Troubleshooting

Windows are matched by exe name and by the end of the window title. If yours differ, edit `PROCESS_NAMES` and `TITLE_SUFFIXES` at the top of the script.

### License

[MIT License](LICENSE)

This is an unofficial tool, not affiliated with the WSJT-X development team.
