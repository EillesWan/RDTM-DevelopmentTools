# -*- coding: utf-8 -*-

"""
一个仅支持本工具生成指令子集的“假基岩版”解释器。

用途：在离线环境验证生成的 .mcfunction 是否能按预期计算并放置方块，
不依赖游戏本体。支持的指令：
    - scoreboard objectives add（仅忽略）
    - scoreboard players set / add / remove / operation
    - execute if score ... matches ... run ...
    - function <命名空间>/<函数名>
    - setblock <x> <y> <z> <方块>
    - titleraw / title（忽略，仅用于进度显示）

计分板按基岩版语义：整数除法、取余都向零截断，数值按 32 位有符号回绕。
"""

import os
import re

GUARD_RE = re.compile(r"^if score (\S+) (\S+) matches (\S+)\s+")


def trunc_div(a: int, b: int) -> int:
    if b == 0:
        raise ZeroDivisionError("scoreboard division by zero")
    quotient = abs(a) // abs(b)
    return -quotient if (a < 0) != (b < 0) else quotient


def trunc_mod(a: int, b: int) -> int:
    return a - trunc_div(a, b) * b


def wrap_int32(value: int) -> int:
    value &= 0xFFFFFFFF
    return value - 0x100000000 if value >= 0x80000000 else value


def in_range(value: int, expression: str) -> bool:
    """解析基岩版 matches 的范围：a、a..、..b、a..b"""
    if ".." in expression:
        low, _, high = expression.partition("..")
        if low and value < int(low):
            return False
        if high and value > int(high):
            return False
        return True
    return value == int(expression)


def load_functions(pack_dir: str) -> dict[str, list[str]]:
    """读取行为包 functions 目录下的所有 .mcfunction"""
    root = os.path.join(pack_dir, "functions")
    functions: dict[str, list[str]] = {}
    for directory, _, files in os.walk(root):
        for file_name in files:
            if not file_name.endswith(".mcfunction"):
                continue
            path = os.path.join(directory, file_name)
            relative = os.path.relpath(path, root).replace(os.sep, "/")
            name = relative[: -len(".mcfunction")]
            with open(path, "r", encoding="utf-8") as file:
                functions[name] = file.read().splitlines()
    return functions


class FakeWorld:
    """模拟世界：保存计分板与方块，解释执行函数"""

    def __init__(self, functions: dict[str, list[str]], max_steps: int = 5_000_000):
        self.functions = functions
        self.scores: dict[str, dict[str, int]] = {}
        self.blocks: dict[tuple[int, int, int], str] = {}
        self.steps = 0
        self.max_steps = max_steps
        self.call_depth = 0

    # ---------- 计分板 ----------
    def get(self, target: str, objective: str) -> int:
        return self.scores.get(objective, {}).get(target, 0)

    def set(self, target: str, objective: str, value: int) -> None:
        self.scores.setdefault(objective, {})[target] = wrap_int32(int(value))

    def _operation(self, line: str) -> None:
        parts = line.split()
        # scoreboard players operation <目标> <目标计分板> <运算符> <来源> <来源计分板>
        target, objective, operator, source, source_objective = parts[3:8]
        left = self.get(target, objective)
        right = self.get(source, source_objective)
        if operator == "=":
            result = right
        elif operator == "+=":
            result = left + right
        elif operator == "-=":
            result = left - right
        elif operator == "*=":
            result = left * right
        elif operator == "/=":
            result = trunc_div(left, right)
        elif operator == "%=":
            result = trunc_mod(left, right)
        elif operator == "><":
            result = right
            self.set(source, source_objective, left)
        elif operator == "<":
            result = min(left, right)
        elif operator == ">":
            result = max(left, right)
        else:
            raise NotImplementedError(f"未知计分板运算符：{operator}")
        self.set(target, objective, result)

    # ---------- 函数执行 ----------
    def run(self, name: str) -> None:
        if name not in self.functions:
            raise KeyError(f"找不到函数：{name}")
        if self.call_depth > 64:
            raise RuntimeError("函数调用层级过深")
        self.call_depth += 1
        try:
            for line in self.functions[name]:
                self.run_line(line)
        finally:
            self.call_depth -= 1

    def run_line(self, line: str) -> None:
        line = line.strip()
        if not line or line.startswith("#"):
            return

        self.steps += 1
        if self.steps > self.max_steps:
            raise RuntimeError("执行指令数超过上限，可能存在死循环")

        if line.startswith("execute "):
            command = self._eval_guards(line[len("execute "):])
            if command is not None:
                self.run_line(command)
            return

        if line.startswith("scoreboard players operation "):
            self._operation(line)
            return

        if line.startswith("scoreboard players "):
            parts = line.split()
            kind = parts[2]
            if kind in ("set", "add", "remove"):
                target, objective, value = parts[3], parts[4], int(parts[5])
                if kind == "set":
                    self.set(target, objective, value)
                elif kind == "add":
                    self.set(target, objective, self.get(target, objective) + value)
                else:
                    self.set(target, objective, self.get(target, objective) - value)
                return
            raise NotImplementedError(line)

        if line.startswith("scoreboard objectives "):
            return

        if line.startswith("function "):
            self.run(line[len("function "):].strip())
            return

        if line.startswith("setblock "):
            parts = line.split()
            position = (int(parts[1]), int(parts[2]), int(parts[3]))
            self.blocks[position] = parts[4]
            return

        if line.startswith(("titleraw ", "title ", "tellraw ")):
            return

        raise NotImplementedError(f"模拟器不支持的指令：{line}")

    def _eval_guards(self, text: str) -> str | None:
        """依次计算 execute 的 if score 条件，全部成立则返回剩余指令"""
        while text.startswith("if score "):
            match = GUARD_RE.match(text)
            if not match:
                raise ValueError(f"无法解析的 execute 指令：{text}")
            target, objective, expression = match.groups()
            if not in_range(self.get(target, objective), expression):
                return None
            text = text[match.end():]
        if text.startswith("run "):
            return text[len("run "):]
        return text

