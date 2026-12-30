![KunLang：穿背带裤的中分小电脑在运球，旁边写着 10 == 0d2.5](https://raw.githubusercontent.com/qwqqq6/KunLang/main/docs/kunlang.png)

# 坤语言 KunLang · 只因语言

**在坤语言里，`10` 读作「两年半」。**

```text
坤> 10 == 两年半 == 5只2因 == 0d2.5
真爱粉
坤> 中分(10)
(5, 2)
坤> 1只0因
第 1 行 | 你干嘛，哎哟！有只必有因，因不能为 0。
```

KunLang 是一门用 Python 风格缩进写的中文脚本语言。默认用 **2.5 进制**记数，运算保留精确分数。每个数都能拆成**只**（分子）和**因**（分母）。

## 安装与开练

需要 Python 3.10 或更高版本，无第三方运行依赖。建议在虚拟环境里安装：

```sh
python -m pip install kunlang
kun --version
kun -c "唱(10 == 两年半)"
kun --demo
```

直接运行 `kun` 进入交互模式，用空行提交多行代码，输入 `散场` 退出。终端找不到 `kun` 时，可以用安装时的同一个 Python 运行 `python -m kun --demo`。

## 五投两中，命中率是 0.1？

把下面的代码写进 UTF-8 编码的 `basketball.kun`，用 `kun basketball.kun` 运行：

```kun
出手 = 0
命中 = 0
练习 时长 到 两年半:
    出手 += 1
    只因 出手 % 2 != 0:
        跳
    命中 += 1

只, 因 = 中分(命中 / 出手)
Rap(因, " 投 ", 只, " 中，命中率：")
唱(背带裤(只, 因))
唱(命中 / 出手 == 0.1)
```

```text
5 投 2 中，命中率：2只5因
真爱粉
```

`练习` 每半年跑一轮，`跳` 让奇数轮不计分。第 2、4 投命中，命中率是五分之二。两年半进制里，`0.1` 正好是 `1 ÷ 2.5`，也就是 40%。

| 写法 | 读法 | 输出 |
| --- | --- | --- |
| `10` | 一个两年半 | `5只2因` |
| `20` | 两个两年半 | `5` |
| `10只4因` | 分子和分母分别用十进制写，自动约分 | `5只2因` |
| `0d0.1` | 加上 `0d`，按普通十进制读 | `1只10因` |

## 下一场：出道夜

两位应援官各投半票，第三位投了负一票。谁收到了 `律师函`？`黄昏见证真正的信徒()` 最后又留下几位？

[阅读出道夜源码](https://github.com/qwqqq6/KunLang/blob/main/examples/debut.kun) · [中文手册](https://github.com/qwqqq6/KunLang/blob/main/docs/guide.md) · [Windows 免安装版](https://github.com/qwqqq6/KunLang/releases/latest) · [反馈问题](https://github.com/qwqqq6/KunLang/issues)

这是一个受蔡徐坤相关网络梗启发的独立语言实验，与艺人本人及其团队无关。解释器不是安全沙箱，请只运行可信脚本。
