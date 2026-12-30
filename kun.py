"""坤语言 / 只因语言. Run with: kun --demo or py kun.py examples/debut.kun."""

from __future__ import annotations

import ast
import gc
import operator
import re
import sys
from collections.abc import Callable, Generator, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from fractions import Fraction
from io import TextIOWrapper
from pathlib import Path
from reprlib import recursive_repr
from typing import Any
from weakref import WeakSet

VERSION = "2.5.0"
HELP = f"""坤语言 KunLang {VERSION} · 只因语言

  kun                       进入交互模式，输入 散场 退出
  kun 文件.kun              运行 UTF-8 脚本
  kun -c "唱(10 == 两年半)"  执行一段代码
  kun -                     从标准输入读取脚本
  kun --demo                看一段两年半练习赛
  kun --version             显示版本
  kun -h, --help            显示帮助"""
DEMO = """唱("全民制作人们大家好！")
练习 时长 到 两年半:
    Rap("练习打卡：", 时长, " 年")
    只因 时长 == 10:
        唱("，正式出道！")
    不然:
        唱()
唱("10 == 5只2因：", 10 == 5只2因)"""
BASE = Fraction(5, 2)
CONSTANTS = {"两年半": BASE, "半年": Fraction(1, 2)}
WORDS = {
    "练习生": "def",
    "偶像练习生": "class",
    "律师函": "raise",
    "公关团队": "try",
    "接函": "except",
    "谢幕": "finally",
    "巡演": "for",
    "在": "in",
    "传球": "return",
    "只因": "if",
    "要不": "elif",
    "不然": "else",
    "练习": "for",
    "到": "in",
    "再练": "while",
    "跳": "continue",
    "退赛": "break",
    "划水": "pass",
    "而且": "and",
    "或者": "or",
    "并非": "not",
    "真爱粉": "True",
    "小黑子": "False",
    "空场": "None",
}
PUNCT = {"（": "(", "）": ")", "：": ":", "，": ","}
MATH: dict[type[ast.operator], Callable[[Any, Any], Any]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
}
COMPARE: dict[type[ast.cmpop], Callable[[Any, Any], bool]] = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.In: lambda member, group: member in group,
}
ZERO_ERROR = "你干嘛，哎哟！有只必有因，因不能为 0。"
TOKEN = re.compile(
    r"""(?P<text>"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|\#.*)"""
    r"|(?P<num>[0-9]+只[0-9]+因|(?:0d)?[0-9]+(?:\.[0-9]+)?)"
    r"|(?P<word>[^\W\d]\w*)|(?P<other>.)"
)


class KunError(Exception):
    def __init__(self, line: int, message: str):
        self.message = message
        super().__init__(f"第 {line} 行 | {message}")


@dataclass(eq=False)
class IdolClass:
    name: str
    methods: dict[str, ast.FunctionDef]


@dataclass(eq=False)
class Idol:
    kind: IdolClass
    fields: dict[str, Any] = field(default_factory=dict)


def number(raw: str, line: int) -> Fraction | None:
    if len(raw) > 1000:
        raise KunError(line, "数字太长了，单个字面量最多 1000 个字符。")
    if raw.endswith("因"):
        top, bottom = raw[:-1].split("只")
        # Defer a zero denominator until execution so 接函 can catch it.
        if not int(bottom):
            return None
        return Fraction(int(top), int(bottom))
    if raw.startswith("0d"):
        return Fraction(raw[2:])
    if any(c not in "012." for c in raw):
        raise KunError(line, f"小黑子露出鸡脚了！两年半进制只有 0、1、2。十进制请写 0d{raw}。")
    whole, _, tail = raw.partition(".")
    value = Fraction(0)
    for digit in whole + tail:
        value = value * BASE + int(digit)
    return value / BASE ** len(tail)


class KunNumber(ast.expr):
    def __init__(self, value: Fraction | None):
        super().__init__()
        self.value = value


class BindNumbers(ast.NodeTransformer):
    """Give each parsed function its own exact numeric literals across REPL runs."""

    def __init__(self, numbers: list[Fraction | None]):
        self.numbers = numbers

    def visit_JoinedStr(self, node: ast.JoinedStr) -> ast.expr:
        raise KunError(node.lineno, "暂不支持插值字符串，试试 Rap 分段输出。")

    def visit_Constant(self, node: ast.Constant) -> ast.expr:
        if type(node.value) is not int:
            return node
        if not 0 <= node.value < len(self.numbers):
            raise KunError(node.lineno, "数字的写法不对，请检查进制。")
        return ast.copy_location(KunNumber(self.numbers[node.value]), node)


def parse(source: str) -> list[ast.stmt]:
    # Keep line numbers intact and bypass Python's floating-point literal parser.
    numbers: list[Fraction | None] = []
    lines: list[str] = []
    for line, text in enumerate(source.splitlines(), 1):
        parts: list[str] = []
        for match in TOKEN.finditer(text):
            token = match.group()
            if match.lastgroup == "num":
                parts.append(f"({len(numbers)})")
                numbers.append(number(token, line))
            elif match.lastgroup == "word":
                parts.append(WORDS.get(token, token))
            elif token in ("'", '"'):
                raise KunError(line, "话还没唱完！字符串少了结尾的引号。")
            else:
                parts.append(PUNCT.get(token, token))
        lines.append("".join(parts))
    try:
        tree = ast.parse("\n".join(lines))
    except IndentationError as exc:
        raise KunError(exc.lineno or 1, "队形乱了！检查冒号后的缩进，建议每层四个空格。") from exc
    except SyntaxError as exc:
        raise KunError(exc.lineno or 1, "节拍没对上，请检查关键字、冒号、括号和运算符。") from exc
    BindNumbers(numbers).visit(tree)
    return tree.body


@recursive_repr(fillvalue="...")
def show(value: Any) -> str:
    if isinstance(value, Fraction):
        if value.denominator == 1:
            return str(value.numerator)
        return f"{value.numerator}只{value.denominator}因"
    if isinstance(value, bool):
        return "真爱粉" if value else "小黑子"
    if isinstance(value, IdolClass):
        return f"<偶像练习生 {value.name}>"
    if isinstance(value, Idol):
        return f"<{value.kind.name} 已出道>"
    if isinstance(value, list):
        return "[" + ", ".join(map(member_text, value)) + "]"
    if isinstance(value, dict):
        pairs = (f"{member_text(k)}: {member_text(v)}" for k, v in value.items())
        return "{" + ", ".join(pairs) + "}"
    if isinstance(value, tuple):
        return "(" + ", ".join(map(show, value)) + ")"
    return "空场" if value is None else str(value)


def member_text(value: Any) -> str:
    return repr(value) if isinstance(value, str) else show(value)


class Flow(Exception):
    def __init__(self, node: ast.stmt, value: Any = None):
        self.node = node
        self.value = value


class Stage:
    """Interpret a small set of AST nodes, without executing Python source."""

    def __init__(self) -> None:
        self.globals: dict[str, Any] = dict(CONSTANTS)
        self.functions: dict[str, ast.FunctionDef] = {}
        self.idols: WeakSet[Idol] = WeakSet()
        self.peak = 0
        self.line = 1

    def run(self, source: str, interactive: bool = False) -> None:
        self.line = 1
        with self.runtime_errors():
            body = parse(source)
            if interactive and len(body) == 1 and isinstance(body[0], ast.Expr):
                value = self.expr(body[0].value, self.globals)
                if value is not None:
                    print(show(value))
            else:
                try:
                    self.block(body, self.globals)
                except Flow as signal:
                    raise KunError(
                        signal.node.lineno, "传球要在函数里，跳和退赛要在循环里。"
                    ) from None

    @contextmanager
    def runtime_errors(self) -> Generator[None, None, None]:
        try:
            yield
        except ZeroDivisionError:
            raise KunError(self.line, ZERO_ERROR) from None
        except IndexError:
            raise KunError(self.line, "站位越界！请检查粉丝团下标。") from None
        except KeyError as exc:
            raise KunError(self.line, f"应援榜上找不到「{show(exc.args[0])}」。") from None
        except RecursionError:
            raise KunError(self.line, "无限返场！函数调用或表达式嵌套太深了。") from None
        except (TypeError, ValueError, OverflowError):
            raise KunError(self.line, "配合失误！请检查数据类型和数字长度。") from None

    def slot(self, target: ast.expr, env: dict[str, Any]) -> tuple[Any, Any]:
        """Resolve a writable location once, even for a[f()] += x."""
        if isinstance(target, ast.Name):
            if target.id in CONSTANTS:
                raise KunError(target.lineno, "练习时长是常量，改不了！")
            return env, target.id
        if isinstance(target, ast.Attribute):
            obj = self.expr(target.value, env)
            if isinstance(obj, Idol):
                return obj.fields, target.attr
            raise KunError(target.lineno, "只有出道实例能修改属性，坤数的只和因只读。")
        if isinstance(target, ast.Subscript):
            return self.index(target, env)
        raise KunError(target.lineno, "请给变量、实例属性或团榜中的一项赋值。")

    def index(self, node: ast.Subscript, env: dict[str, Any]) -> tuple[Any, Any]:
        group = self.expr(node.value, env)
        key = self.expr(node.slice, env)
        self.line = node.lineno
        if isinstance(group, list):
            if not isinstance(key, Fraction) or key.denominator != 1:
                raise KunError(node.lineno, "粉丝团下标要用整数；两年半不是整数。")
            return group, int(key)
        if isinstance(group, dict):
            return group, key
        raise KunError(node.lineno, "只有粉丝团和应援榜支持下标。")

    def assign(self, target: ast.expr, value: Any, env: dict[str, Any]) -> None:
        if isinstance(target, ast.Tuple):
            if not isinstance(value, (tuple, list)) or len(target.elts) != len(value):
                raise KunError(target.lineno, "接球人数不对，变量和数据要一一对应。")
            for part, item in zip(target.elts, value):
                self.assign(part, item, env)
            return
        group, key = self.slot(target, env)
        self.line = target.lineno
        group[key] = value

    def update(self, stmt: ast.AugAssign, env: dict[str, Any]) -> None:
        target = stmt.target
        group, key = self.slot(target, env)
        if isinstance(target, ast.Name):
            previous = self.expr(target, env)
        elif isinstance(target, ast.Attribute) and key not in group:
            raise KunError(target.lineno, f"还没有属性「{key}」。")
        else:
            previous = group[key]
        other = self.expr(stmt.value, env)
        self.line = stmt.lineno
        group[key] = self.calc(stmt.op, previous, other)

    def block(self, body: list[ast.stmt], env: dict[str, Any]) -> None:
        for stmt in body:
            self.line = stmt.lineno
            match stmt:
                case ast.Expr(value=value):
                    self.expr(value, env)
                case ast.Assign(targets=[target], value=value):
                    self.assign(target, self.expr(value, env), env)
                case ast.AugAssign():
                    self.update(stmt, env)
                case ast.If(test=test, body=yes, orelse=no):
                    self.block(yes if self.expr(test, env) else no, env)
                case ast.For() | ast.While():
                    self.loop(stmt, env)
                case ast.FunctionDef():
                    self.check_function(stmt, env)
                    self.functions[stmt.name] = stmt
                case ast.ClassDef():
                    self.define_class(stmt, env)
                case ast.Raise(exc=exc, cause=None) if exc is not None:
                    raise KunError(stmt.lineno, show(self.expr(exc, env)))
                case ast.Try():
                    self.handle(stmt, env)
                case ast.Return(value=value):
                    raise Flow(stmt, self.expr(value, env) if value else None)
                case ast.Break() | ast.Continue():
                    raise Flow(stmt)
                case ast.Pass():
                    pass
                case _:
                    raise KunError(stmt.lineno, "这个动作还没练过，暂不支持这条语句。")

    def handle(self, stmt: ast.Try, env: dict[str, Any]) -> None:
        # 接函 原因: uses the handler's single identifier as a message binding.
        handler = stmt.handlers[0] if stmt.handlers else None
        name = None
        if handler:
            if (
                len(stmt.handlers) != 1
                or handler.name is not None
                or not isinstance(handler.type, (ast.Name, type(None)))
            ):
                raise KunError(handler.lineno, "只需一位公关：请写「接函:」或「接函 原因:」。")
            name = handler.type.id if isinstance(handler.type, ast.Name) else None
            if name in CONSTANTS:
                raise KunError(handler.lineno, "接函的变量名不能是常量。")
        try:
            with self.runtime_errors():
                self.block(stmt.body, env)
        except KunError as exc:
            if handler is None:
                raise
            if name is not None:
                env[name] = exc.message
            self.block(handler.body, env)
        else:
            self.block(stmt.orelse, env)
        finally:
            self.block(stmt.finalbody, env)

    def rounds(self, stmt: ast.For | ast.While, env: dict[str, Any]) -> Iterator[Any]:
        if isinstance(stmt, ast.While):
            while self.expr(stmt.test, env):
                yield None
            return
        limit = self.expr(stmt.iter, env)
        if isinstance(limit, (list, dict)):
            yield from tuple(limit)
            return
        if not isinstance(limit, Fraction) or limit < 0 or (limit * 2).denominator != 1:
            raise KunError(stmt.lineno, "练习按半年打卡，时长必须是半年的非负整数倍。")
        for step in range(1, int(limit * 2) + 1):
            yield Fraction(step, 2)

    def loop(self, stmt: ast.For | ast.While, env: dict[str, Any]) -> None:
        for item in self.rounds(stmt, env):
            if isinstance(stmt, ast.For):
                self.assign(stmt.target, item, env)
            try:
                self.block(stmt.body, env)
            except Flow as signal:
                if isinstance(signal.node, ast.Break):
                    return
                if not isinstance(signal.node, ast.Continue):
                    raise
        self.block(stmt.orelse, env)

    def check_function(self, node: ast.FunctionDef, env: dict[str, Any]) -> None:
        args = node.args
        names = [arg.arg for arg in args.args]
        if (
            env is not self.globals
            or node.decorator_list
            or node.returns
            or args.defaults
            or args.kwonlyargs
            or args.vararg
            or args.kwarg
            or args.posonlyargs
            or any(arg.annotation for arg in args.args)
            or len(set(names)) != len(names)
            or set(names) & CONSTANTS.keys()
        ):
            raise KunError(node.lineno, "练习生请在顶层定义，只收不重名的普通参数。")

    def define_class(self, node: ast.ClassDef, env: dict[str, Any]) -> None:
        if (
            env is not self.globals
            or node.bases
            or node.keywords
            or node.decorator_list
            or node.name in CONSTANTS
        ):
            raise KunError(node.lineno, "偶像练习生只支持顶层普通类，暂不支持继承。")
        methods = {}
        for method in node.body:
            if isinstance(method, ast.Pass):
                continue
            if not isinstance(method, ast.FunctionDef) or not method.args.args:
                raise KunError(method.lineno, "类里请定义方法，首个参数留给自己。")
            self.check_function(method, env)
            if method.name in methods:
                raise KunError(method.lineno, f"「{method.name}」已经上过台了，方法不能重名。")
            methods[method.name] = method
        env[node.name] = IdolClass(node.name, methods)

    def debut(self, args: list[Any], line: int) -> Idol:
        if not args or not isinstance(args[0], IdolClass):
            raise KunError(line, "找不到偶像练习生，试试 出道(类名, 参数)。")
        idol = Idol(args[0])
        init = idol.kind.methods.get("初舞台")
        if init is not None:
            self.invoke(init, args[1:], line, idol)
        elif len(args) > 1:
            raise KunError(line, "没有初舞台方法，出道时只需要类名。")
        self.idols.add(idol)
        self.peak = max(self.peak, len(self.idols))
        return idol

    def call(self, name: str, args: list[Any], line: int) -> Any:
        self.line = line
        if name == "出道":
            return self.debut(args, line)
        if name == "粉丝团":
            return list(args[0]) if len(args) == 1 and isinstance(args[0], list) else args
        if name == "应援榜":
            if not args:
                return {}
            if len(args) == 1 and isinstance(args[0], dict):
                return dict(args[0])
            raise KunError(line, "应援榜接收一张已有的榜，或留空。")
        if name == "人数":
            if len(args) == 1 and isinstance(args[0], (list, dict)):
                return Fraction(len(args[0]))
            raise KunError(line, "人数需要一个粉丝团或应援榜。")
        if name in ("黄昏", "黄昏见证真正的信徒", "巅峰", "巅峰产生虚伪的拥护"):
            if args:
                raise KunError(line, f"{name} 不需要参数。")
            if name.startswith("巅峰"):
                return Fraction(self.peak)
            gc.collect()
            return Fraction(len(self.idols))
        if name in ("唱", "Rap"):
            print(
                *map(show, args), sep=" " if name == "唱" else "", end="\n" if name == "唱" else ""
            )
            return None
        if name == "中分" and len(args) == 1 and isinstance(args[0], Fraction):
            return Fraction(args[0].numerator), Fraction(args[0].denominator)
        if (
            name == "背带裤"
            and len(args) == 2
            and all(isinstance(x, Fraction) and x.denominator == 1 for x in args)
        ):
            return args[0] / args[1]
        if name in ("中分", "背带裤"):
            raise KunError(line, "中分收一个坤数，背带裤收两个整数。")
        if name not in self.functions:
            raise KunError(line, f"还没出道！找不到练习生「{name}」。")
        return self.invoke(self.functions[name], args, line)

    def invoke(
        self, fn: ast.FunctionDef, args: list[Any], line: int, idol: Idol | None = None
    ) -> Any:
        expected = len(fn.args.args) - int(idol is not None)
        if len(args) != expected:
            raise KunError(line, f"「{fn.name}」要接 {expected} 个参数，收到了 {len(args)} 个。")
        if idol is not None:
            args = [idol, *args]
        local = {arg.arg: value for arg, value in zip(fn.args.args, args)}
        try:
            self.block(fn.body, local)
        except Flow as signal:
            if isinstance(signal.node, ast.Return):
                return signal.value
            raise KunError(signal.node.lineno, "跳和退赛只能用在当前练习生的循环里。") from None
        return None

    def method(self, obj: Any, name: str, args: list[Any], line: int) -> Any:
        self.line = line
        if isinstance(obj, Idol) and name in obj.kind.methods:
            return self.invoke(obj.kind.methods[name], args, line, obj)
        if isinstance(obj, list) and len(args) == 1:
            if name == "入团":
                obj.append(args[0])
                return None
            if name == "脱粉":
                if args[0] not in obj:
                    raise KunError(line, "查无此粉！这位还没入团。")
                obj.remove(args[0])
                return None
        if isinstance(obj, dict):
            if name == "查票" and len(args) == 1:
                return obj.get(args[0], Fraction(0))
            if name == "打榜" and len(args) in (1, 2):
                vote = args[1] if len(args) == 2 else Fraction(1)
                score = obj.get(args[0], Fraction(0))
                if not isinstance(vote, Fraction) or not isinstance(score, Fraction):
                    raise KunError(line, "打榜分值和原分值都要是坤数。")
                obj[args[0]] = score + vote
                return obj[args[0]]
        raise KunError(line, f"找不到方法「{name}」，请检查对象和参数个数。")

    def calc(self, op: ast.operator, left: Any, right: Any) -> Any:
        if isinstance(op, ast.Add) and isinstance(left, str) and isinstance(right, str):
            return left + right
        if type(op) in MATH and isinstance(left, Fraction) and isinstance(right, Fraction):
            return MATH[type(op)](left, right)
        raise KunError(self.line, "算术支持坤数的 + - * / %，两段文字可以用 + 拼接。")

    def expr(self, node: ast.expr, env: dict[str, Any]) -> Any:
        self.line = node.lineno
        match node:
            case KunNumber(value=None):
                raise KunError(node.lineno, ZERO_ERROR)
            case KunNumber(value=value):
                return value
            case ast.List(elts=items):
                return [self.expr(item, env) for item in items]
            case ast.Dict(keys=keys, values=values):
                board = {}
                for key, val in zip(keys, values):
                    if key is None:
                        raise KunError(node.lineno, "应援榜暂不支持展开。")
                    label = self.expr(key, env)
                    board[label] = self.expr(val, env)
                return board
            case ast.Subscript():
                group, key = self.index(node, env)
                return group[key]
            case ast.Constant(value=value) if isinstance(value, (str, bool)) or value is None:
                return value
            case ast.Name(id=name):
                if name in env:
                    return env[name]
                if name in self.globals:
                    return self.globals[name]
                raise KunError(node.lineno, f"查无此坤！「{name}」还没赋值。")
            case ast.Call(func=ast.Name(id=name), args=args, keywords=[]):
                return self.call(name, [self.expr(a, env) for a in args], node.lineno)
            case ast.Call(func=ast.Attribute(value=obj, attr=name), args=args, keywords=[]):
                return self.method(
                    self.expr(obj, env), name, [self.expr(a, env) for a in args], node.lineno
                )
            case ast.Attribute(value=obj, attr=attr):
                val = self.expr(obj, env)
                if isinstance(val, Idol):
                    if attr not in val.fields:
                        raise KunError(node.lineno, f"{val.kind.name} 还没有属性「{attr}」。")
                    return val.fields[attr]
                if isinstance(val, Fraction) and attr in ("只", "因"):
                    return Fraction(val.numerator if attr == "只" else val.denominator)
                raise KunError(node.lineno, "只有坤数才有只和因，只有出道实例有自定义属性。")
            case ast.BinOp(left=left, op=op, right=right):
                a, b = self.expr(left, env), self.expr(right, env)
                self.line = node.lineno
                return self.calc(op, a, b)
            case ast.UnaryOp(op=ast.Not(), operand=arg):
                return not self.expr(arg, env)
            case ast.UnaryOp(op=(ast.UAdd() | ast.USub()) as op, operand=arg):
                val = self.expr(arg, env)
                if isinstance(val, Fraction):
                    return -val if isinstance(op, ast.USub) else val
            case ast.BoolOp(op=op, values=values):
                for item in values:
                    val = self.expr(item, env)
                    if bool(val) == isinstance(op, ast.Or):
                        return val
                return val
            case ast.Compare(left=first, ops=ops, comparators=rest):
                prev = self.expr(first, env)
                for test, item in zip(ops, rest):
                    if type(test) not in COMPARE:
                        raise KunError(node.lineno, "比较请用 ==、!=、<、<=、> 或 >=。")
                    val = self.expr(item, env)
                    if not COMPARE[type(test)](prev, val):
                        return False
                    prev = val
                return True
        raise KunError(node.lineno, "这个表达式还没出道。")


def repl(stage: Stage) -> None:
    print(f"坤语言 v{VERSION} 出道版 | 试试 唱(10 == 5只2因) | 多行以空行结束，输入 散场 退出。")
    while True:
        try:
            source = input("坤> ")
            if source.strip() == "散场":
                return
            if source.split("#")[0].rstrip().endswith((":", "：")):
                while (line := input("... ")).strip():
                    source += "\n" + line
            stage.run(source, interactive=True)
        except KunError as exc:
            print(exc, file=sys.stderr)
        except EOFError:
            return
        except KeyboardInterrupt:
            print("\n本轮退赛。")


def main(argv: list[str]) -> int:
    stage = Stage()
    try:
        if not argv and sys.stdin.isatty():
            repl(stage)
        elif not argv or argv == ["-"]:
            stage.run(sys.stdin.read())
        elif argv == ["--demo"]:
            stage.run(DEMO)
        elif len(argv) == 2 and argv[0] == "-c":
            stage.run(argv[1])
        elif argv == ["--version"]:
            print(f"坤语言 KunLang v{VERSION} 出道版")
        elif len(argv) == 1 and not argv[0].startswith("-"):
            stage.run(Path(argv[0]).read_text(encoding="utf-8-sig"))
        elif argv in (["-h"], ["--help"]):
            print(HELP)
        else:
            print(HELP, file=sys.stderr)
            return 2
    except (KunError, OSError, UnicodeError) as exc:
        print(exc, file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\n本轮退赛。", file=sys.stderr)
        return 130
    return 0


def cli() -> int:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if isinstance(stream, TextIOWrapper) and not stream.isatty():
            stream.reconfigure(encoding="utf-8-sig" if stream is sys.stdin else "utf-8")
    return main(sys.argv[1:])


if __name__ == "__main__":
    raise SystemExit(cli())
