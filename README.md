![KunLang：穿背带裤的中分小电脑在运球，屏幕旁写着 10 == 0d2.5](docs/kunlang.png)

<h1 align="center">坤语言 KunLang · 又名只因语言</h1>

<p align="center">
  <strong>练习时长两年半，写成代码只要两个字符：<code>10</code>。</strong>
</p>

<p align="center">
  <a href="https://pypi.org/project/kunlang/"><img src="https://img.shields.io/pypi/v/kunlang.svg" alt="KunLang 在 PyPI 的版本"></a>
</p>

<p align="center">
  <a href="https://github.com/qwqqq6/KunLang/releases/download/v2.5.0/KunLang-2.5.0-windows-x64.zip"><strong>下载 Windows 免安装版</strong></a> ·
  <a href="https://github.com/qwqqq6/KunLang/releases/tag/v2.5.0">v2.5.0 出道版</a> ·
  <a href="docs/guide.md">中文手册</a> ·
  <a href="examples/debut.kun">出道夜源码</a>
</p>

```text
坤> 10 == 两年半 == 5只2因 == 0d2.5
真爱粉
坤> 中分(10)
(5, 2)
坤> 1只0因
第 1 行 | 你干嘛，哎哟！有只必有因，因不能为 0。
```

坤语言是一门用 Python 风格缩进写的中文脚本语言。默认进制是 **2.5**，每个数都能拆成**只**（分子）和**因**（分母）。`中分` 负责拆，`背带裤` 负责把两边扣回来。

## 第一次上台

**Python 3.10+** · 从 [PyPI](https://pypi.org/project/kunlang/) 安装，无第三方运行依赖。建议在虚拟环境中运行：

```sh
python -m pip install kunlang
kun -c "唱(10 == 两年半)"
kun --demo
```

第二条命令会输出 `真爱粉`。如果终端找不到 `kun`，可用同一个 Python 运行 `python -m kun --demo`。Windows 可把 `python` 换成 `py`，macOS 和 Linux 可用 `python3`。

**Windows x64** · [下载 ZIP](https://github.com/qwqqq6/KunLang/releases/download/v2.5.0/KunLang-2.5.0-windows-x64.zip)，解压后双击 `kun.exe` 就能打字，不用装 Python。也可以在解压目录打开 PowerShell：

```powershell
.\kun.exe -c "唱(10 == 两年半)"
.\kun.exe --demo
.\kun.exe examples\debut.kun
```

<details>
<summary><strong>从源码运行或离线安装</strong></summary>

在项目根目录直接运行解释器和投篮示例：

```sh
python kun.py -c "唱(10 == 两年半)"
python kun.py examples/demo.kun
```

要把 `kun` 安装到当前虚拟环境，可以在项目根目录运行：

```sh
python -m pip install .
kun --version
kun --demo
```

也可以下载 [Python wheel](https://github.com/qwqqq6/KunLang/releases/download/v2.5.0/kunlang-2.5.0-py3-none-any.whl)，在下载目录运行：

```sh
python -m pip install ./kunlang-2.5.0-py3-none-any.whl
python -m kun --demo
```

wheel 含解释器和内置演示。要看完整的 `.kun` 文件，请下载 [源码包](https://github.com/qwqqq6/KunLang/releases/download/v2.5.0/kunlang-2.5.0.tar.gz) 或 Windows 版。

</details>

不带参数运行 `kun`、`.\kun.exe` 或 `python kun.py` 就会进入交互模式。看到 `坤>` 后直接输入表达式，用空行提交多行代码，输入 `散场` 退出。

## 五投两中，命中率为什么是 0.1？

```kun
练习生 篮球(命中, 出手):
    传球 命中 / 出手

出手 = 0
命中 = 0
练习 时长 到 两年半:
    出手 += 1
    只因 出手 % 2 != 0:
        跳
    命中 += 1

命中率 = 篮球(命中, 出手)
Rap(出手, " 投 ", 命中, " 中，命中率：")
唱(命中率)
唱(命中率 == 0.1)
```

```text
5 投 2 中，命中率：2只5因
真爱粉
```

`练习` 每半年投一次，`跳` 跳过奇数次投篮的计分。第 2、4 投命中，正好是五分之二。小数点右边第一位的权重是 `1 ÷ 2.5`，所以在坤语言里，`0.1` 就是十进制的 **40%**。

| 写法 | 怎么读 | `唱` 出来 |
| :--- | :--- | :--- |
| `10`、`20` | 一个、两个「两年半」 | `5只2因`、`5` |
| `0.1`、`0.01` | 两年半的倒数、倒数的平方 | `2只5因`、`4只25因` |
| `10只4因` | 只和因都按十进制读，自动约分 | `5只2因` |
| `0d0.1` | 加 `0d`，按普通十进制读 | `1只10因` |

> **小黑子速查**：裸数只有 `0`、`1`、`2`。想写十进制的五，用 `0d5` 或 `20`。结果中的整数按十进制显示，非整数显示为最简分数。

## 梗是怎么运行的

| 想做什么 | 坤语言 | 对照手册 |
| :--- | :--- | :--- |
| 拆分、重组分数 | `只, 因 = 中分(x)`、`背带裤(只, 因)` | [坤数](docs/guide.md#坤数) |
| 输出、跳过本轮、定义函数 | `唱`、`Rap`、`跳`、`练习生`、`传球` | [唱跳与篮球](docs/guide.md#唱跳与篮球) |
| 判断、循环、退出 | `只因`、`要不`、`不然`、`再练`、`退赛` | [语法速查](docs/guide.md#语法速查) |
| 定义类、初始化、创建实例 | `偶像练习生`、`初舞台`、`出道` | [偶像练习生与出道](docs/guide.md#偶像练习生与出道) |
| 遍历列表和字典 | `巡演 成员 在 团:`、`粉丝团`、`应援榜` | [粉丝团与应援榜](docs/guide.md#粉丝团与应援榜) |
| 抛错、捕获、收尾 | `律师函`、`公关团队`、`接函`、`谢幕` | [律师函与公关团队](docs/guide.md#律师函与公关团队) |
| 统计实例峰值、触发垃圾回收 | `巅峰()`、`黄昏()` | [巅峰与黄昏](docs/guide.md#巅峰与黄昏) |

### 出道夜：小黑子往榜里投了负一票

```kun
榜 = 应援榜()
巡演 票数 在 粉丝团(1只2因, 1只2因, -1):
    公关团队:
        只因 票数 < 0:
            律师函 "小黑子，不能倒扣票数！"
        榜.打榜("坤坤", 票数)
    接函 原因:
        唱(原因)
唱("有效票数：", 榜.查票("坤坤"))
```

```text
小黑子，不能倒扣票数！
有效票数： 1
```

两张半票合成一票。完整的 [出道夜](examples/debut.kun) 会接着跑满五轮，最后再问一句：`黄昏见证真正的信徒()`，到底还有几位？

## 从哪里开始读源码

先看 [投篮练习](examples/demo.kun)，再看 [出道夜](examples/debut.kun)。解释器集中在 [kun.py](kun.py)：`number` 解析坤数，`parse` 处理中文关键字和缩进，`Stage` 执行语句。行为示例见 [测试用例](tests/test_kun.py)。

<details>
<summary><strong>运行测试与构建发行包</strong></summary>

在源码根目录运行：

```sh
python -m unittest discover -s tests
python -m pip install build
python -m build
```

仅在 Windows x64 上使用 64 位 Python 构建免安装包：

```powershell
py -m pip install "pyinstaller>=6.11,<7"
py tools/build_windows.py
```

[构建脚本](tools/build_windows.py) 会验证版本、分数输出和出道夜示例，再把程序、示例、手册与运行时许可打进 `dist/` 下的 ZIP。

</details>

遇到问题？先查 [翻车现场](docs/guide.md#翻车现场)。[提交问题](https://github.com/qwqqq6/KunLang/issues/new) 时，请附上最短的 `.kun` 脚本、预期输出、实际输出和 `--version` 的结果。

---

本项目是独立创作的编程语言实验，灵感来自蔡徐坤相关网络梗，与艺人本人及其团队无关。解释器不是安全沙箱，请只运行可信脚本。Windows 程序未做数字签名，发行文件可用 [SHA-256 清单](https://github.com/qwqqq6/KunLang/releases/download/v2.5.0/SHA256SUMS.txt) 核对。
