import io
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction
from itertools import product
from pathlib import Path
from unittest.mock import patch

import kun

ROOT = Path(__file__).resolve().parents[1] / "examples"


def run(src):
    out = io.StringIO()
    with redirect_stdout(out):
        kun.Stage().run(src)
    return out.getvalue().strip()


class TestKun(unittest.TestCase):
    def test_places(self):
        for digits in product("012", repeat=5):
            raw = "".join(digits[:3]) + "." + "".join(digits[3:])
            expected = sum(int(d) * Fraction(5, 2) ** (2 - i) for i, d in enumerate(digits))
            self.assertEqual(kun.number(raw, 1), expected, raw)

    def test_literals(self):
        self.assertEqual(
            run("唱(10, 20, 100, 0.1, 0.01, 0001, 0d2.5 == 两年半)"),
            "5只2因 5 25只4因 2只5因 4只25因 1 真爱粉",
        )
        self.assertEqual(run("唱(10 * 0.1 == 1, 0d0.1 + 0d0.2 == 0d0.3)"), "真爱粉 真爱粉")

    def test_fraction(self):
        self.assertEqual(
            run("x = -10只4因\n只, 因 = 中分(x)\n唱(x.只, x.因, 背带裤(只, 因), 中分(0))"),
            "-5 2 -5只2因 (0, 1)",
        )
        self.assertEqual(
            run("唱(背带裤(1, -2), 2 + 半年 == 10, 10.只, 10.因)"), "-1只2因 真爱粉 5 2"
        )

    def test_demo(self):
        self.assertIn(
            "5 投 2 中。命中率： 2只5因", run((ROOT / "demo.kun").read_text(encoding="utf-8"))
        )

    def test_loop(self):
        self.assertEqual(run("练习 年 到 两年半：\n    唱（年）"), "1只2因\n1\n3只2因\n2\n5只2因")
        self.assertEqual(run("练习 年 到 0:\n    唱(年)"), "")
        self.assertEqual(
            run("i=0\n再练 真爱粉:\n    i+=1\n    只因 i==2:\n        退赛\n唱(i)"), "2"
        )

    def test_control(self):
        self.assertEqual(
            run(
                "只因 小黑子 而且 未知:\n    划水\n要不 并非 小黑子 或者 未知:\n    唱(1 < 2 < 10, 2 < 1 < 未知)\n不然:\n    唱(0)"
            ),
            "真爱粉 小黑子",
        )
        self.assertEqual(
            run(
                "练习生 投篮(x):\n    练习 t 到 10:\n        只因 t >= x:\n            传球 t\n唱(投篮(1), 投篮(20))"
            ),
            "1 空场",
        )

    def test_strings(self):
        self.assertEqual(
            run('只因你太美 = "跳，99#只因" # 3\n唱（只因你太美 + "！"，1）'), "跳，99#只因！ 1"
        )

    def test_repl(self):
        lines = ["练习生 投篮(x):", "    传球 x + 10", "", "投篮(1)", "散场"]
        with patch("builtins.input", side_effect=lines), redirect_stdout(io.StringIO()) as out:
            kun.repl(kun.Stage())
        self.assertTrue(out.getvalue().endswith("7只2因\n"))

    def test_bad_inputs(self):
        cases = [
            ("1只0因", "有只必有因"),
            ("1/0", "有只必有因"),
            ("3", "0d3"),
            ("2.5", "0d2.5"),
            ("x", "查无此坤"),
            ("跳", "循环里"),
            ("传球 2", "函数里"),
            ("练习 t 到 0.1:\n    划水", "半年"),
            ("两年半 = 2", "常量"),
            ("只因 1\n    划水", "节拍"),
            ("只因 1:\n唱(1)", "队形"),
            ('唱("hi)', "引号"),
            ("x=1\n唱(1/0)", "第 2 行"),
            ('唱("x".只)', "坤数"),
            ('唱(f"{99}")', "插值"),
            ('中分("x")', "中分"),
            ("出道()", "找不到"),
            ("练习生 f(a):\n    划水\nf()", "参数"),
            ('1+"x"', "算术"),
            ("唱({1, 2})", "表达式"),
        ]
        for expr, message in cases:
            with self.subTest(expr=expr), self.assertRaisesRegex(kun.KunError, message):
                run(expr)

    def test_fans(self):
        result = run("""团 = 粉丝团([1, 2])
团.入团(10)
团[0] += 1
团[-1] = 半年
团.脱粉(2)
唱(团, 人数(团), 团[1], 2 在 团)
甲, 乙 = 团
唱(甲, 乙, [1])""")
        self.assertEqual(result, "[2, 1只2因] 2 1只2因 真爱粉\n2 1只2因 [1]")

    def test_boards(self):
        result = run("""榜 = 应援榜({"甲": 1})
榜["乙"] = 半年
榜["乙"] += 半年
唱(榜.打榜("甲"), 榜.查票("丙"), 人数(榜))
巡演 名字 在 榜:
    唱(名字, 榜[名字])
唱(榜)""")
        self.assertEqual(result, "2 0 2\n甲 2\n乙 1\n{'甲': 2, '乙': 1}")

    def test_update_once(self):
        self.assertEqual(
            run("练习生 下标():\n    唱(1)\n    传球 0\n团=[1]\n团[下标()] += 1\n唱(团)"), "1\n[2]"
        )

    def test_tour_snapshot(self):
        self.assertEqual(
            run("团=[1,2]\n巡演 人 在 团:\n    团.脱粉(人)\n    唱(人)\n唱(人数(团))"), "1\n2\n0"
        )

    def test_cyclic_display(self):
        self.assertEqual(run("团=[]\n团.入团(团)\n唱(团)"), "[...]")

    def test_classes(self):
        result = run("""偶像练习生 歌手:
    练习生 初舞台(自己, 名字):
        自己.名字 = 名字
        自己.票 = []
    练习生 加票(自己, 值):
        自己.票.入团(值)
        传球 人数(自己.票)
甲 = 出道(歌手, "甲")
乙 = 出道(歌手, "乙")
唱(甲.加票(10), 乙.名字, 甲.票, 乙.票, 甲 != 乙)""")
        self.assertEqual(result, "1 乙 [5只2因] [] 真爱粉")

    def test_gc(self):
        result = run("""偶像练习生 选手:
    划水
甲 = 出道(选手)
乙 = 出道(选手)
甲.互关 = 乙
乙.互关 = 甲
团 = [甲]
甲 = 空场
乙 = 空场
唱(巅峰(), 黄昏())
团 = 空场
唱(巅峰产生虚伪的拥护(), 黄昏见证真正的信徒())""")
        self.assertEqual(result, "2 2\n2 0")
        self.assertEqual(run("唱(巅峰(), 黄昏())"), "0 0")

    def test_exception_flow(self):
        result = run("""练习生 返场():
    公关团队:
        传球 10
    接函:
        唱("错误")
    谢幕:
        唱("完成")
唱(返场())
练习 t 到 10:
    公关团队:
        退赛
    接函:
        唱("错误")
    谢幕:
        唱("最后一跳")""")
        self.assertEqual(result, "完成\n5只2因\n最后一跳")

    def test_nested_letter(self):
        result = run("""公关团队:
    公关团队:
        律师函 "一审"
    接函 消息:
        律师函 消息 + "改判"
    谢幕:
        唱("退庭")
接函 原因:
    唱(原因)""")
        self.assertEqual(result, "退庭\n一审改判")
        with self.assertRaisesRegex(kun.KunError, "第 2 行.*出错"):
            run('公关团队:\n    律师函 "出错"\n谢幕:\n    划水')

    def test_catch_runtime(self):
        cases = [
            ("1只0因", "因不能"),
            ("1 / 0", "因不能"),
            ("[][0]", "越界"),
            ("[1][10]", "整数"),
            ('{}["甲"]', "找不到"),
            ("2.只 = 1", "只读"),
            ("[].脱粉(1)", "查无此粉"),
            ('{}.打榜(1, "票")', "坤数"),
            ("[].其他()", "找不到"),
            ("出道(1)", "找不到"),
        ]
        for expr, text in cases:
            with self.subTest(expr=expr):
                self.assertIn(text, run(f"公关团队:\n    {expr}\n接函 原因:\n    唱(原因)"))
        self.assertEqual(run("只因 小黑子:\n    唱(1只0因)\n唱(1)"), "1")
        with self.assertRaisesRegex(kun.KunError, "0d3"):
            run("公关团队:\n    唱(3)\n接函:\n    划水")

    def test_debut(self):
        result = run((ROOT / "debut.kun").read_text(encoding="utf-8"))
        self.assertEqual(result.count("收到律师函"), 1)
        self.assertIn("坤坤累计 5 票。", result)
        self.assertTrue(result.endswith("巅峰产生虚伪的拥护： 3\n黄昏见证真正的信徒： 2"))

    def test_cli(self):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(kun.main([str(ROOT / "demo.kun")]), 0)
            self.assertEqual(kun.main(["-c", "唱(1/0)"]), 1)
            self.assertEqual(kun.main(["--help"]), 0)
            self.assertEqual(kun.main(["-c"]), 2)

    def test_packaged_cli(self):
        with redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as err:
            self.assertEqual(kun.main(["--version"]), 0)
            self.assertEqual(kun.main(["--demo"]), 0)
            self.assertEqual(kun.main(["--unknown"]), 2)
        self.assertIn(kun.VERSION, out.getvalue())
        self.assertEqual(out.getvalue().count("练习打卡"), 5)
        self.assertIn("正式出道", out.getvalue())
        self.assertIn("--help", err.getvalue())

    def test_stdin(self):
        with (
            patch.object(sys, "stdin", io.StringIO("唱(10)")),
            redirect_stdout(io.StringIO()) as out,
        ):
            self.assertEqual(kun.main(["-"]), 0)
        self.assertEqual(out.getvalue(), "5只2因\n")


if __name__ == "__main__":
    unittest.main()
