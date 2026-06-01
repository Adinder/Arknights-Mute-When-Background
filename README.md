# Arknights-Mute-When-Background
This script provides a mute function for Arknights when it is not running in the foreground.
# Arknights Auto Mute

Windows 下的明日方舟自动静音工具。

当明日方舟不在前台时自动静音，切回游戏时自动恢复音量，无需手动调整 Windows 音量合成器。

## 功能

* 自动检测 Arknights 是否为当前前台窗口
* 切换到其他程序时自动静音
* 返回游戏时自动恢复声音
* 支持多实例检测
* 占用资源极低（500ms 检测一次）

## 系统要求

* Windows 10 / Windows 11
* Python 3.10+

## 安装依赖

```bash
pip install -r requirements.txt
```

或：

```bash
pip install pycaw psutil comtypes
```

## 运行

```bash
python arknights_mute.py
```

启动后：

* 明日方舟位于前台 → 声音正常
* 切换到浏览器、QQ、微信等窗口 → 自动静音
* 返回明日方舟 → 自动恢复音量

## 原理

程序通过：

* Windows API 获取当前前台窗口
* psutil 获取 Arknights 进程
* pycaw 调用 Windows 音量合成器

仅对 Arknights 进程进行静音控制，不影响系统其它程序声音。

## 已测试环境

* Windows 10
* Windows 11

## License

MIT License
