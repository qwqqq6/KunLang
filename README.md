# KunLang · 坤语言

**在坤语言里，`10` 读作「两年半」。**

又名只因语言。用 Python 风格的缩进写中文脚本，用 2.5 进制记数，把每个数中分成「只」和「因」。

```text
坤> 10 == 5只2因 == 两年半
真爱粉
坤> 中分(0.1)
(2, 5)
坤> 1只0因
第 1 行 | 你干嘛，哎哟！有只必有因，因不能为 0。
```

[下载发行版](https://github.com/qwqqq6/KunLang/releases/latest) · [中文手册](docs/guide.md) · [出道夜](examples/debut.kun) · [投篮练习](examples/demo.kun)

## 第一轮练习

**Windows x64**：下载 Release 中的 `KunLang-2.5.0-windows-x64.zip`，解压后双击 `kun.exe`。无需单独安装 Python。输入 `散场` 退出；也可以在解压目录打开 PowerShell：

```powershell
.\kun.exe --demo
.\kun.exe examples\debut.kun
.\kun.exe -c "唱(10 * 0.1)"
```

**已有 Python 3.10+**：在源码根目录运行 `python kun.py --demo`，无需安装依赖。要把 `kun` 装成命令，在虚拟环境里运行：

```sh
python -m pip install .
kun --version
kun --demo
kun examples/demo.kun
```

也可以把第一行换成 `python -m pip install ./kunlang-2.5.0-py3-none-any.whl` 安装 Release 中的离线包。只有 wheel 时可用 `python -m kun --demo`，示例脚本随源码和 Windows 压缩包提供。Windows 可以把 `python` 换成 `py`，macOS / Linux 通常使用 `python3`。

## 写一段 .kun

```kun
练习生 篮球(命中, 出手):
    只因 出手 == 0:
        律师函 "还没出手，怎么算命中率？"
    传球 命中 / 出手

练习 时长 到 两年半:
    只因 时长 < 10:
        跳
    Rap("五投两中，命中率：")
    唱(篮球(2, 20))
```

每轮过半年，第五轮输出 `五投两中，命中率：2只5因`。裸数 `20` 是十进制的 5，`0.1` 是五分之二。写普通十进制用 `0d5`，写分数用 `2只5因`，运算全程保留精确分数。

| 语法 | 用途 |
| --- | --- |
| `中分(x)`、`背带裤(只, 因)` | 取出或组合分子、分母 |
| `练习生`、`传球` | 定义函数、返回值 |
| `偶像练习生`、`出道` | 定义类、创建实例 |
| `粉丝团`、`应援榜`、`巡演` | 列表、字典、遍历 |
| `公关团队`、`律师函`、`接函`、`谢幕` | 尝试、抛错、捕获、收尾 |

## 开发与构建

以下命令从源码根目录运行。运行解释器仅需标准库，构建工具另装。Windows 打包脚本会校验版本、分数输出和出道夜示例，再把程序、示例、手册与运行时许可放进 `dist/` 下的 ZIP。

```sh
python -m unittest discover -s tests
python -m pip install build
python -m build
```

```powershell
# 仅在 64 位 Windows 上构建免安装包
py -m pip install "pyinstaller>=6.11,<7"
py tools/build_windows.py
```

这是独立创作的娱乐性语言实验，与艺人本人及其团队无关。解释器不是安全沙箱，请只运行可信脚本。Windows 版本未做数字签名。
