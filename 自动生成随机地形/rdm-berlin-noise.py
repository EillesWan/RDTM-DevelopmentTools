# -*- coding: utf-8 -*-

"""
《我的世界：基岩版》柏林噪声（Perlin Noise）随机地形生成工具

功能一（结构文件）：
    按照用户输入的柏林噪声参数计算地形高度场，生成一个 `.mcstructure` 结构文件。
    结构可直接放进行为包的 structures 目录，或用结构方块加载粘贴。

功能二（指令包）：
    生成一套基岩版行为包（.mcfunction 指令）。指令在游戏内读取计分板中由用户
    设定的噪声参数，逐列计算柏林噪声并填充方块。同一套参数下，指令生成的地形
    与本程序直接生成的结构文件完全一致。

算法说明：
    1. 基岩版计分板只能保存 32 位整数，因此本工具使用 1/1024 的定点整数来
       实现柏林噪声的平滑插值，结构文件与指令包共用同一套整数运算流程；
    2. 哈希只取格点坐标的低 8 位，因此地形每 256 个噪声格点循环一次，
       既避免整数溢出，也方便在指令中用整数实现；
    3. 指令包的地形区域与方块种类在生成时写死，噪声参数（种子、倍频数、
       网格尺寸、频率倍增、振幅衰减、振幅、基准高度）在游戏内用计分板修改。

使用方法：
    python rdm-berlin-noise.py                  # 交互式菜单
    python rdm-berlin-noise.py structure -h     # 生成结构文件的可选参数
    python rdm-berlin-noise.py commands -h      # 生成指令包的可选参数

Copyright © 2026-present 金羿Eilles
版权所有 © 2026至今 金羿Eilles

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
"""

import argparse
import json
import os
import re
import uuid
from dataclasses import dataclass
from typing import List, Optional, Callable

try:
    from TrimMCStruct import Block, Structure
except ImportError as exc:  # pragma: no cover - 仅在缺少依赖时触发
    raise SystemExit("缺少依赖 TrimMCStruct，请先执行：pip install TrimMCStruct numpy") from exc

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MAX_OCTAVES = 6          # 指令包最多展开的倍频数
MAX_SIZE = 64            # 单边最大列数（结构方块单边上限）
MAX_HEIGHT = 256         # 结构文件最大高度
FIXED = 1024             # 定点精度，1024 = 2^10
HASH_MOD = 256           # 哈希周期（格点坐标取低 8 位）
HASH_X, HASH_Z, HASH_S = 73, 151, 37
FREQ_MAX = 1_000_000     # 噪声频率上限，防止 32 位乘法溢出

# 8 个方向的梯度，供哈希值低 3 位索引（与指令中的 #gx0..#gx7 对应）
GRADIENTS = (
    (1, 0),
    (-1, 0),
    (0, 1),
    (0, -1),
    (1, 1),
    (-1, 1),
    (1, -1),
    (-1, -1),
)

OBJECTIVE_RE = re.compile(r"^[A-Za-z0-9_.+-]{1,16}$")
NAMESPACE_RE = re.compile(r"^[a-z0-9_]{1,32}$")
BLOCK_RE = re.compile(r"^[A-Za-z0-9_:.+-]+$")


# ==========================================================================
# 一、整数柏林噪声算法（结构文件与指令包共用）
# ==========================================================================


def trunc_div(a: int, b: int) -> int:
    """基岩版计分板 `/=` 的语义：向零截断的整数除法"""
    if b == 0:
        raise ZeroDivisionError("除数为 0")
    quotient = abs(a) // abs(b)
    return -quotient if (a < 0) != (b < 0) else quotient


def trunc_mod(a: int, b: int) -> int:
    """基岩版计分板 `%=` 的语义：余数符号与被除数一致"""
    return a - trunc_div(a, b) * b


def _smooth(t: int) -> int:
    """平滑插值系数 s = 3t² - 2t³，返回 [0, FIXED] 的定点整数"""
    t2 = t * t // FIXED
    t3 = t2 * t // FIXED
    return 3 * t2 - 2 * t3


def perlin_octave(x: int, z: int, freq: int, seed_term: int) -> int:
    """
    单层二维柏林噪声采样。

    :param x: 世界 X 坐标
    :param z: 世界 Z 坐标
    :param freq: 噪声格点尺寸（每多少方块一个格点）
    :param seed_term: 种子项，(seed % 256) * 37
    :return: 归一化到 [-FIXED, FIXED] 的定点噪声值

    此函数与 `build_octave_function()` 生成的 `noise_oct.mcfunction`
    逐条指令对应，修改时须同步修改两边。
    """
    freq = max(1, int(freq))
    lattice_x, frac_x_blocks = divmod(int(x), freq)
    lattice_z, frac_z_blocks = divmod(int(z), freq)

    fx = frac_x_blocks * FIXED // freq
    fz = frac_z_blocks * FIXED // freq

    hx = lattice_x % HASH_MOD
    hz = lattice_z % HASH_MOD
    hx1 = (hx + 1) % HASH_MOD
    hz1 = (hz + 1) % HASH_MOD

    hx73 = hx * HASH_X
    hz151 = hz * HASH_Z
    hx1_73 = hx1 * HASH_X
    hz1_151 = hz1 * HASH_Z

    h00 = (hx73 + hz151 + seed_term) % HASH_MOD
    h10 = (hx1_73 + hz151 + seed_term) % HASH_MOD
    h01 = (hx73 + hz1_151 + seed_term) % HASH_MOD
    h11 = (hx1_73 + hz1_151 + seed_term) % HASH_MOD

    def dot(hash_value: int) -> int:
        grad_x, grad_z = GRADIENTS[hash_value % len(GRADIENTS)]
        return trunc_div(grad_x * fx + grad_z * fz, 2)

    d00 = dot(h00)
    d10 = dot(h10)
    d01 = dot(h01)
    d11 = dot(h11)

    sx = _smooth(fx)
    sz = _smooth(fz)

    a = d00 + trunc_div((d10 - d00) * sx, FIXED)
    b = d01 + trunc_div((d11 - d01) * sx, FIXED)
    return a + trunc_div((b - a) * sz, FIXED)


def fractal_accumulator(x: int, z: int, noise: "NoiseParams") -> int:
    """
    分形噪声的累加值（单位：1/1024 方块），与指令中的 `#acc` 一一对应。
    """
    seed_term = (int(noise.seed) % HASH_MOD) * HASH_S
    freq = max(1, int(noise.scale))
    amp = int(noise.amplitude)
    total = 0
    for _ in range(int(noise.octaves)):
        total += perlin_octave(x, z, freq, seed_term) * amp
        freq = min(FREQ_MAX, max(1, trunc_div(freq * noise.lacunarity, 100)))
        amp = trunc_div(amp * noise.persistence, 100)
    return total


def fractal_height(x: int, z: int, noise: "NoiseParams") -> int:
    """计算某一列的分形柏林噪声高度（未做区域裁剪）"""
    accumulator = fractal_accumulator(x, z, noise)
    return trunc_div(noise.base_height * FIXED + accumulator + FIXED // 2, FIXED)


# ==========================================================================
# 二、参数数据类与校验
# ==========================================================================


@dataclass
class NoiseParams:
    """柏林噪声参数（结构文件直接使用，指令包作为默认值写入计分板）"""

    seed: int = 20231127        # 随机种子
    octaves: int = 4            # 倍频数（叠加的噪声层数）
    scale: int = 16             # 基础网格尺寸：每多少方块一个噪声格点
    lacunarity: int = 200       # 频率倍增（百分比，200 即每层频率 ×2）
    persistence: int = 50       # 振幅衰减（百分比，50 即每层振幅 ×0.5）
    amplitude: int = 16         # 基础振幅（方块数）
    base_height: int = 32       # 基准高度（未加噪声时的地形高度）


@dataclass
class TerrainArea:
    """地形区域（指令包中这些值会被写死进指令）"""

    width: int = 16             # X 方向列数
    depth: int = 16             # Z 方向列数
    origin_x: int = 0           # 起始 X 坐标
    origin_z: int = 0           # 起始 Z 坐标
    min_y: int = 0              # 最低 Y
    max_y: int = 63             # 最高 Y
    sea_level: int = 30         # 水平面高度，低于 min_y 表示不生成水

    @property
    def height(self) -> int:
        return self.max_y - self.min_y + 1

    @property
    def columns(self) -> int:
        return self.width * self.depth


@dataclass
class BlockSet:
    """地形方块配置"""

    filler: str = "stone"               # 深层填充方块
    subsurface: str = "dirt"            # 表层下的过渡方块
    surface: str = "grass_block"        # 表层方块
    liquid: str = "water"               # 液体方块
    air: str = "air"                    # 空气方块（结构文件中用于填充上方）
    subsurface_thickness: int = 3       # 过渡层厚度（0 表示不生成）


@dataclass
class CommandPackConfig:
    """指令包生成配置"""

    output_dir: str = ""
    namespace: str = "rdm_noise"
    param_objective: str = "rdm_noise"
    temp_objective: str = "rdm_tmp"
    control_objective: str = "rdm_ctrl"
    max_octaves: int = 4            # 生成的倍频函数数量（游戏内可在此范围内调整）
    columns_per_tick: int = 4       # 每刻生成多少列
    clear_above: bool = False       # 是否把地形上方的方块置为空气（或水）
    pack_name: str = "RDM 柏林噪声地形"


def _check(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def validate_noise(noise: NoiseParams) -> None:
    _check(1 <= noise.octaves <= MAX_OCTAVES, f"倍频数需在 1~{MAX_OCTAVES} 之间")
    _check(1 <= noise.scale <= 4096, "网格尺寸需在 1~4096 之间")
    _check(10 <= noise.lacunarity <= 400, "频率倍增需在 10~400 之间（百分比）")
    _check(0 <= noise.persistence <= 100, "振幅衰减需在 0~100 之间（百分比）")
    _check(0 <= noise.amplitude <= 128, "振幅需在 0~128 之间")
    _check(-2048 <= noise.base_height <= 2048, "基准高度需在 -2048~2048 之间")
    _check(-(2 ** 31) <= noise.seed < 2 ** 31, "种子需为 32 位有符号整数")


def validate_area(area: TerrainArea) -> None:
    _check(1 <= area.width <= MAX_SIZE, f"区域宽度需在 1~{MAX_SIZE} 之间")
    _check(1 <= area.depth <= MAX_SIZE, f"区域深度需在 1~{MAX_SIZE} 之间")
    _check(-64 <= area.min_y < area.max_y <= 319, "Y 范围需满足 -64 ≤ 最低Y < 最高Y ≤ 319")
    _check(area.height <= MAX_HEIGHT, f"结构高度不能超过 {MAX_HEIGHT} 格")
    _check(-30000000 <= area.origin_x <= 30000000, "起始 X 坐标超出世界范围")
    _check(-30000000 <= area.origin_z <= 30000000, "起始 Z 坐标超出世界范围")
    _check(
        area.min_y - 1 <= area.sea_level <= area.max_y,
        "水平面高度需在 最低Y-1 ~ 最高Y 之间（低于最低Y 表示不生成水）",
    )


def validate_blocks(blocks: BlockSet) -> None:
    for label, name in (
        ("填充方块", blocks.filler),
        ("过渡方块", blocks.subsurface),
        ("表层方块", blocks.surface),
        ("液体方块", blocks.liquid),
        ("空气方块", blocks.air),
    ):
        _check(bool(name) and bool(BLOCK_RE.match(name)), f"{label}名称无效：{name!r}")
    _check(0 <= blocks.subsurface_thickness <= 16, "过渡层厚度需在 0~16 之间")


def validate_pack_config(config: CommandPackConfig) -> None:
    _check(bool(config.output_dir), "输出文件夹不能为空")
    _check(bool(NAMESPACE_RE.match(config.namespace)), "函数命名空间只能包含小写字母、数字、下划线")
    for label, name in (
        ("参数计分板", config.param_objective),
        ("临时计分板", config.temp_objective),
        ("控制计分板", config.control_objective),
    ):
        _check(bool(OBJECTIVE_RE.match(name)), f"{label}名称无效：{name!r}（1~16 位字母、数字或 _ . + -）")
    _check(
        len({config.param_objective, config.temp_objective, config.control_objective}) == 3,
        "三个计分板名称必须互不相同",
    )
    _check(1 <= config.max_octaves <= MAX_OCTAVES, f"最大倍频数需在 1~{MAX_OCTAVES} 之间")
    _check(1 <= config.columns_per_tick <= 16, "每刻生成列数需在 1~16 之间")



# ==========================================================================
# 三、地形分层与 .mcstructure 结构文件
# ==========================================================================


def clamp_height(height: int, area: TerrainArea) -> int:
    return max(area.min_y, min(area.max_y, height))


def column_block_ranges(height: int, area: TerrainArea, blocks: BlockSet) -> list[tuple[int, int, str]]:
    """
    返回一列地形自下而上的方块区段列表 [(起始Y, 结束Y, 方块名), ...]。

    结构文件生成与验证脚本都用此函数，确保分层规则只有一处定义。
    """
    h = clamp_height(height, area)
    ranges: list[tuple[int, int, str]] = []
    thickness = max(0, blocks.subsurface_thickness)

    if thickness > 0:
        stone_top = h - thickness - 1
        if stone_top >= area.min_y:
            ranges.append((area.min_y, stone_top, blocks.filler))
        dirt_start = max(area.min_y, h - thickness)
        if dirt_start <= h - 1:
            ranges.append((dirt_start, h - 1, blocks.subsurface))
    else:
        if h - 1 >= area.min_y:
            ranges.append((area.min_y, h - 1, blocks.filler))

    ranges.append((h, h, blocks.surface))

    if area.sea_level >= area.min_y and h < area.sea_level:
        water_start = max(h + 1, area.min_y)
        water_end = min(area.sea_level, area.max_y)
        if water_start <= water_end:
            ranges.append((water_start, water_end, blocks.liquid))

    return ranges


def parse_block(identifier: str) -> Block:
    """把 `stone` / `minecraft:stone` 解析为 Block 对象"""
    name = identifier.strip()
    if ":" in name:
        namespace, base_name = name.split(":", 1)
    else:
        namespace, base_name = "minecraft", name
    return Block(namespace, base_name)


def build_structure(
    noise: NoiseParams,
    area: TerrainArea,
    blocks: BlockSet,
    fill_air: bool = True,
) -> tuple[Structure, dict]:
    """
    根据噪声参数生成地形结构。

    :return: (Structure 对象, 统计信息字典)
    """
    validate_noise(noise)
    validate_area(area)
    validate_blocks(blocks)

    size = (area.width, area.height, area.depth)
    struct = Structure(size, fill=parse_block(blocks.air) if fill_air else None)

    block_cache: dict[str, Block] = {}
    block_counts: dict[str, int] = {}
    heights: list[int] = []

    for index_x in range(area.width):
        world_x = area.origin_x + index_x
        for index_z in range(area.depth):
            world_z = area.origin_z + index_z
            height = clamp_height(fractal_height(world_x, world_z, noise), area)
            heights.append(height)
            for start_y, end_y, block_name in column_block_ranges(height, area, blocks):
                block = block_cache.get(block_name)
                if block is None:
                    block = parse_block(block_name)
                    block_cache[block_name] = block
                struct.fill_blocks(
                    (index_x, start_y - area.min_y, index_z),
                    (index_x, end_y - area.min_y, index_z),
                    block,
                )
                block_counts[block_name] = block_counts.get(block_name, 0) + (end_y - start_y + 1)

    stats = {
        "size": size,
        "columns": area.columns,
        "heights": heights,
        "min_height": min(heights),
        "max_height": max(heights),
        "block_counts": block_counts,
    }
    return struct, stats


def ensure_structure_extension(path: str) -> str:
    if not path.lower().endswith(".mcstructure"):
        path += ".mcstructure"
    return path


def generate_structure_file(
    noise: NoiseParams,
    area: TerrainArea,
    blocks: BlockSet,
    output_path: str,
    fill_air: bool = True,
) -> dict:
    """生成 .mcstructure 文件并返回统计信息"""
    struct, stats = build_structure(noise, area, blocks, fill_air)
    output_path = ensure_structure_extension(os.path.abspath(output_path))
    directory = os.path.dirname(output_path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(output_path, "wb") as file:
        struct.dump(file)
    stats["path"] = output_path
    return stats


def describe_structure(stats: dict, noise: NoiseParams, area: TerrainArea) -> str:
    counts = "、".join(f"{name} × {count}" for name, count in stats["block_counts"].items())
    return (
        f"结构文件已生成：{stats['path']}\n"
        f"  区域：X {area.origin_x}~{area.origin_x + area.width - 1}，"
        f"Z {area.origin_z}~{area.origin_z + area.depth - 1}，"
        f"Y {area.min_y}~{area.max_y}（尺寸 {stats['size'][0]}×{stats['size'][1]}×{stats['size'][2]}）\n"
        f"  高度范围：{stats['min_height']} ~ {stats['max_height']}，共 {stats['columns']} 列\n"
        f"  方块统计：{counts}\n"
        f"  噪声参数：种子 {noise.seed}，倍频 {noise.octaves}，网格 {noise.scale}，"
        f"频率倍增 {noise.lacunarity}%，振幅衰减 {noise.persistence}%，"
        f"振幅 {noise.amplitude}，基准高度 {noise.base_height}"
    )


# ==========================================================================
# 四、指令包：噪声与列生成函数
# ==========================================================================


def build_octave_function(temp: str, param: str) -> list[str]:
    """
    生成单层柏林噪声计算函数（noise_oct_*.mcfunction）。

    输入：临时计分板中的 #x、#z、#freq、#s37
    输出：把本层噪声值累加到 #acc，并更新 #freq、#amp
    """
    t = temp
    p = param
    lines: list[str] = []

    def add(text: str) -> None:
        lines.append(text)

    add("# 单层柏林噪声采样：输入 #x #z #freq #s37，结果累加到 #acc")

    # 格点坐标（向下取整）与小数值
    for axis, lattice, remainder, frac in (
        ("x", "lx", "rx", "fx"),
        ("z", "lz", "rz", "fz"),
    ):
        add(f"scoreboard players operation #{lattice} {t} = #{axis} {t}")
        add(f"scoreboard players operation #{lattice} {t} /= #freq {t}")
        add(f"scoreboard players operation #{remainder} {t} = #{axis} {t}")
        add(f"scoreboard players operation #{remainder} {t} %= #freq {t}")
        add(f"execute if score #{remainder} {t} matches ..-1 run scoreboard players remove #{lattice} {t} 1")
        add(f"execute if score #{remainder} {t} matches ..-1 run scoreboard players operation #{remainder} {t} += #freq {t}")
        add(f"scoreboard players operation #{frac} {t} = #{remainder} {t}")
        add(f"scoreboard players operation #{frac} {t} *= #k1024 {t}")
        add(f"scoreboard players operation #{frac} {t} /= #freq {t}")

    # 格点坐标取低 8 位
    for lattice, hashed in (("lx", "hx"), ("lz", "hz")):
        add(f"scoreboard players operation #{hashed} {t} = #{lattice} {t}")
        add(f"scoreboard players operation #{hashed} {t} %= #k256 {t}")
        add(f"execute if score #{hashed} {t} matches ..-1 run scoreboard players operation #{hashed} {t} += #k256 {t}")

    for base, shifted in (("hx", "hx1"), ("hz", "hz1")):
        add(f"scoreboard players operation #{shifted} {t} = #{base} {t}")
        add(f"scoreboard players add #{shifted} {t} 1")
        add(f"scoreboard players operation #{shifted} {t} %= #k256 {t}")

    for source, product, constant in (
        ("hx", "hx73", "#k73"),
        ("hz", "hz151", "#k151"),
        ("hx1", "hx1_73", "#k73"),
        ("hz1", "hz1_151", "#k151"),
    ):
        add(f"scoreboard players operation #{product} {t} = #{source} {t}")
        add(f"scoreboard players operation #{product} {t} *= {constant} {t}")

    # 四个角点的哈希值
    for corner, first, second in (
        ("h00", "hx73", "hz151"),
        ("h10", "hx1_73", "hz151"),
        ("h01", "hx73", "hz1_151"),
        ("h11", "hx1_73", "hz1_151"),
    ):
        add(f"scoreboard players operation #{corner} {t} = #{first} {t}")
        add(f"scoreboard players operation #{corner} {t} += #{second} {t}")
        add(f"scoreboard players operation #{corner} {t} += #s37 {t}")
        add(f"scoreboard players operation #{corner} {t} %= #k256 {t}")


    # 梯度索引与点积
    for corner in ("h00", "h10", "h01", "h11"):
        add(f"scoreboard players operation #gi {t} = #{corner} {t}")
        add(f"scoreboard players operation #gi {t} %= #k8 {t}")
        add(f"scoreboard players operation #gx_{corner} {t} = #gx0 {t}")
        add(f"scoreboard players operation #gy_{corner} {t} = #gy0 {t}")
        for index in range(1, len(GRADIENTS)):
            add(
                f"execute if score #gi {t} matches {index} run "
                f"scoreboard players operation #gx_{corner} {t} = #gx{index} {t}"
            )
            add(
                f"execute if score #gi {t} matches {index} run "
                f"scoreboard players operation #gy_{corner} {t} = #gy{index} {t}"
            )
        add(f"scoreboard players operation #d_{corner} {t} = #gx_{corner} {t}")
        add(f"scoreboard players operation #d_{corner} {t} *= #fx {t}")
        add(f"scoreboard players operation #t1 {t} = #gy_{corner} {t}")
        add(f"scoreboard players operation #t1 {t} *= #fz {t}")
        add(f"scoreboard players operation #d_{corner} {t} += #t1 {t}")
        add(f"scoreboard players operation #d_{corner} {t} /= #k2 {t}")

    # 平滑插值系数
    for frac, smooth in (("fx", "sx"), ("fz", "sz")):
        add(f"scoreboard players operation #t2 {t} = #{frac} {t}")
        add(f"scoreboard players operation #t2 {t} *= #{frac} {t}")
        add(f"scoreboard players operation #t2 {t} /= #k1024 {t}")
        add(f"scoreboard players operation #t3 {t} = #t2 {t}")
        add(f"scoreboard players operation #t3 {t} *= #{frac} {t}")
        add(f"scoreboard players operation #t3 {t} /= #k1024 {t}")
        add(f"scoreboard players operation #{smooth} {t} = #t2 {t}")
        add(f"scoreboard players operation #{smooth} {t} *= #k3 {t}")
        add(f"scoreboard players operation #t3 {t} *= #k2 {t}")
        add(f"scoreboard players operation #{smooth} {t} -= #t3 {t}")

    # 两次线性插值
    for result, low, high in (
        ("a", "d_h00", "d_h10"),
        ("b", "d_h01", "d_h11"),
    ):
        add(f"scoreboard players operation #ta {t} = #{high} {t}")
        add(f"scoreboard players operation #ta {t} -= #{low} {t}")
        add(f"scoreboard players operation #ta {t} *= #sx {t}")
        add(f"scoreboard players operation #ta {t} /= #k1024 {t}")
        add(f"scoreboard players operation #{result} {t} = #{low} {t}")
        add(f"scoreboard players operation #{result} {t} += #ta {t}")

    add(f"scoreboard players operation #smp {t} = #b {t}")
    add(f"scoreboard players operation #smp {t} -= #a {t}")
    add(f"scoreboard players operation #smp {t} *= #sz {t}")
    add(f"scoreboard players operation #smp {t} /= #k1024 {t}")
    add(f"scoreboard players operation #smp {t} += #a {t}")

    # 累加本层结果，并更新振幅与频率
    add(f"scoreboard players operation #smp {t} *= #amp {t}")
    add(f"scoreboard players operation #acc {t} += #smp {t}")
    add(f"scoreboard players operation #amp {t} *= #persistence {p}")
    add(f"scoreboard players operation #amp {t} /= #k100 {t}")
    add(f"scoreboard players operation #freq {t} *= #lacunarity {p}")
    add(f"scoreboard players operation #freq {t} /= #k100 {t}")
    add(f"execute if score #freq {t} matches ..0 run scoreboard players set #freq {t} 1")
    add(f"execute if score #freq {t} matches {FREQ_MAX + 1}.. run scoreboard players set #freq {t} {FREQ_MAX}")

    return lines



def build_noise_column_function(config: CommandPackConfig) -> list[str]:
    """生成分形噪声入口函数（noise_column.mcfunction）：计算 #x、#z 所在列"""
    t = config.temp_objective
    p = config.param_objective
    namespace = config.namespace

    lines = [
        "# 计算当前列 #x、#z 的分形柏林噪声，结果保存在 #acc（单位：1/1024 方块）",
        f"scoreboard players set #acc {t} 0",
        f"scoreboard players operation #freq {t} = #scale {p}",
        f"execute if score #freq {t} matches ..0 run scoreboard players set #freq {t} 1",
        f"scoreboard players operation #amp {t} = #amplitude {p}",
        f"scoreboard players operation #seed8 {t} = #seed {p}",
        f"scoreboard players operation #seed8 {t} %= #k256 {t}",
        f"execute if score #seed8 {t} matches ..-1 run scoreboard players operation #seed8 {t} += #k256 {t}",
        f"scoreboard players operation #s37 {t} = #seed8 {t}",
        f"scoreboard players operation #s37 {t} *= #k37 {t}",
    ]
    for index in range(1, config.max_octaves + 1):
        lines.append(
            f"execute if score #octaves {p} matches {index}.. run function {namespace}/noise_oct"
        )
    return lines


def build_column_function(
    column_index: int,
    world_x: int,
    world_z: int,
    area: TerrainArea,
    blocks: BlockSet,
    config: CommandPackConfig,
) -> list[str]:
    """生成单列地形填充函数（col_xxxx.mcfunction）"""
    t = config.temp_objective
    p = config.param_objective

    lines = [
        f"# 第 {column_index} 列：x={world_x}, z={world_z}",
        f"scoreboard players set #x {t} {world_x}",
        f"scoreboard players set #z {t} {world_z}",
        f"function {config.namespace}/noise_column",
        f"scoreboard players operation #h {t} = #base_height {p}",
        f"scoreboard players operation #h {t} *= #k1024 {t}",
        f"scoreboard players operation #h {t} += #acc {t}",
        f"scoreboard players operation #h {t} += #k512 {t}",
        f"scoreboard players operation #h {t} /= #k1024 {t}",
        f"execute if score #h {t} matches ..{area.min_y - 1} run scoreboard players set #h {t} {area.min_y}",
        f"execute if score #h {t} matches {area.max_y + 1}.. run scoreboard players set #h {t} {area.max_y}",
    ]

    # 深层填充方块
    for y in range(area.min_y, area.max_y + 1):
        lines.append(
            f"execute if score #h {t} matches {y}.. run setblock {world_x} {y} {world_z} {blocks.filler}"
        )

    # 表层下方的过渡方块
    thickness = max(0, blocks.subsurface_thickness)
    if thickness > 0:
        for y in range(area.min_y, area.max_y):
            low = y + 1
            high = min(y + thickness, area.max_y)
            lines.append(
                f"execute if score #h {t} matches {low}..{high} run "
                f"setblock {world_x} {y} {world_z} {blocks.subsurface}"
            )

    # 表层方块
    for y in range(area.min_y, area.max_y + 1):
        lines.append(
            f"execute if score #h {t} matches {y} run setblock {world_x} {y} {world_z} {blocks.surface}"
        )

    # 水面：高度低于水平面的部分填液体
    if area.sea_level >= area.min_y:
        for y in range(area.min_y + 1, min(area.sea_level, area.max_y) + 1):
            lines.append(
                f"execute if score #h {t} matches ..{y - 1} run "
                f"setblock {world_x} {y} {world_z} {blocks.liquid}"
            )

    # 地形上方的空气（可选）
    if config.clear_above:
        air_start = max(area.min_y, area.sea_level + 1)
        if area.sea_level < area.min_y:
            air_start = area.min_y
        for y in range(air_start, area.max_y + 1):
            lines.append(
                f"execute if score #h {t} matches ..{y - 1} run "
                f"setblock {world_x} {y} {world_z} {blocks.air}"
            )

    return lines



# ==========================================================================
# 五、指令包：计分板、驱动函数与打包
# ==========================================================================


def build_constant_lines(temp: str) -> list[str]:
    """生成写入计分板的运算常量"""
    t = temp
    lines = [
        f"scoreboard players set #k1024 {t} {FIXED}",
        f"scoreboard players set #k100 {t} 100",
        f"scoreboard players set #k256 {t} {HASH_MOD}",
        f"scoreboard players set #k8 {t} {len(GRADIENTS)}",
        f"scoreboard players set #k73 {t} {HASH_X}",
        f"scoreboard players set #k151 {t} {HASH_Z}",
        f"scoreboard players set #k37 {t} {HASH_S}",
        f"scoreboard players set #k512 {t} {FIXED // 2}",
        f"scoreboard players set #k2 {t} 2",
        f"scoreboard players set #k3 {t} 3",
    ]
    for index, (grad_x, grad_z) in enumerate(GRADIENTS):
        lines.append(f"scoreboard players set #gx{index} {t} {grad_x}")
        lines.append(f"scoreboard players set #gy{index} {t} {grad_z}")
    return lines


def build_init_function(area: TerrainArea, config: CommandPackConfig) -> list[str]:
    """生成初始化函数：创建计分板、写入常量"""
    p = config.param_objective
    t = config.temp_objective
    c = config.control_objective
    lines = [
        "# 初始化：创建计分板并写入常量（可重复执行）",
        f'scoreboard objectives add {p} dummy "RDM Noise Params"',
        f'scoreboard objectives add {t} dummy "RDM Noise Temp"',
        f'scoreboard objectives add {c} dummy "RDM Noise Ctrl"',
        f"scoreboard players set #running {c} 0",
        f"scoreboard players set #cursor {c} 0",
        f"scoreboard players set #total {c} {area.columns}",
        f"scoreboard players set #notified {c} 1",
        "# —— 运算常量 ——",
    ]
    lines.extend(build_constant_lines(t))
    return lines


def build_defaults_function(noise: NoiseParams, config: CommandPackConfig) -> list[str]:
    """生成默认噪声参数函数"""
    p = config.param_objective
    octaves = min(noise.octaves, config.max_octaves)
    return [
        "# 噪声默认参数：可自行修改这些数值后再次执行本函数",
        f"scoreboard players set #seed {p} {noise.seed}",
        f"scoreboard players set #octaves {p} {octaves}",
        f"scoreboard players set #scale {p} {noise.scale}",
        f"scoreboard players set #lacunarity {p} {noise.lacunarity}",
        f"scoreboard players set #persistence {p} {noise.persistence}",
        f"scoreboard players set #amplitude {p} {noise.amplitude}",
        f"scoreboard players set #base_height {p} {noise.base_height}",
    ]


def build_start_function(area: TerrainArea, config: CommandPackConfig) -> list[str]:
    """生成开始函数：校验并修正参数，重置进度后启动"""
    p = config.param_objective
    c = config.control_objective
    return [
        "# 参数校验与启动（重复执行会重置进度）",
        f"execute if score #octaves {p} matches ..0 run scoreboard players set #octaves {p} 1",
        f"execute if score #octaves {p} matches {config.max_octaves + 1}.. "
        f"run scoreboard players set #octaves {p} {config.max_octaves}",
        f"execute if score #scale {p} matches ..0 run scoreboard players set #scale {p} 1",
        f"execute if score #scale {p} matches 4097.. run scoreboard players set #scale {p} 4096",
        f"execute if score #lacunarity {p} matches ..9 run scoreboard players set #lacunarity {p} 10",
        f"execute if score #lacunarity {p} matches 401.. run scoreboard players set #lacunarity {p} 400",
        f"execute if score #persistence {p} matches ..-1 run scoreboard players set #persistence {p} 0",
        f"execute if score #persistence {p} matches 101.. run scoreboard players set #persistence {p} 100",
        f"execute if score #amplitude {p} matches ..-1 run scoreboard players set #amplitude {p} 0",
        f"execute if score #amplitude {p} matches 129.. run scoreboard players set #amplitude {p} 128",
        f"execute if score #base_height {p} matches ..{area.min_y - 1} "
        f"run scoreboard players set #base_height {p} {area.min_y}",
        f"execute if score #base_height {p} matches {area.max_y + 1}.. "
        f"run scoreboard players set #base_height {p} {area.max_y}",
        f"scoreboard players set #cursor {c} 0",
        f"scoreboard players set #notified {c} 0",
        f"scoreboard players set #running {c} 1",
    ]


def build_stop_function(config: CommandPackConfig) -> list[str]:
    """生成停止函数"""
    return [
        "# 停止生成",
        f"scoreboard players set #running {config.control_objective} 0",
    ]



def build_tick_function(area: TerrainArea, config: CommandPackConfig) -> list[str]:
    """生成每刻驱动函数（由 tick.json 自动调用）"""
    c = config.control_objective
    namespace = config.namespace
    total = area.columns
    progress = (
        '{"rawtext":[{"text":"柏林噪声地形生成中 "},'
        '{"score":{"name":"#cursor","objective":"%s"}},'
        '{"text":" / "},'
        '{"score":{"name":"#total","objective":"%s"}}]}'
    ) % (c, c)
    finished = '{"rawtext":[{"text":"柏林噪声地形生成完毕"}]}'

    lines = [
        "# 每刻驱动：检查运行状态、显示进度并推进生成",
        f"execute if score #running {c} matches 1 run titleraw @a actionbar {progress}",
    ]
    for _ in range(config.columns_per_tick):
        lines.append(f"execute if score #running {c} matches 1 run function {namespace}/step")
    lines.append(
        f"execute if score #running {c} matches 0 if score #notified {c} matches 0 "
        f"if score #cursor {c} matches {total} run titleraw @a actionbar {finished}"
    )
    lines.append(
        f"execute if score #running {c} matches 0 if score #notified {c} matches 0 "
        f"if score #cursor {c} matches {total} run scoreboard players set #notified {c} 1"
    )
    return lines


def build_step_function(area: TerrainArea, config: CommandPackConfig, column_names: list[str]) -> list[str]:
    """生成单步函数：按 #cursor 调用对应的列函数并推进游标"""
    c = config.control_objective
    namespace = config.namespace
    total = area.columns
    lines = ["# 推进一列：按 #cursor 调用对应列函数，完成后游标 +1"]
    for index, name in enumerate(column_names):
        lines.append(
            f"execute if score #running {c} matches 1 if score #cursor {c} matches {index} "
            f"run function {namespace}/{name}"
        )
    lines.append(f"execute if score #running {c} matches 1 run scoreboard players add #cursor {c} 1")
    lines.append(
        f"execute if score #running {c} matches 1 if score #cursor {c} matches {total}.. "
        f"run scoreboard players set #running {c} 0"
    )
    return lines


def build_manifest(config: CommandPackConfig) -> dict:
    """生成行为包 manifest.json 内容"""
    return {
        "format_version": 2,
        "header": {
            "name": config.pack_name,
            "description": "由 rdm-berlin-noise.py 生成的柏林噪声地形指令包",
            "uuid": str(uuid.uuid4()),
            "version": [1, 0, 0],
            "min_engine_version": [1, 20, 0],
        },
        "modules": [
            {
                "description": "柏林噪声地形生成函数",
                "type": "data",
                "uuid": str(uuid.uuid4()),
                "version": [1, 0, 0],
            }
        ],
    }


def write_text_file(path: str, lines: list[str]) -> None:
    """按 UTF-8（无 BOM）、LF 换行写入文本文件"""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        file.write("\n".join(lines))
        if lines:
            file.write("\n")


def count_commands(lines: list[str]) -> int:
    """统计函数中的实际指令条数（忽略注释与空行）"""
    return sum(1 for line in lines if line.strip() and not line.lstrip().startswith("#"))



def build_readme(
    noise: NoiseParams,
    area: TerrainArea,
    blocks: BlockSet,
    config: CommandPackConfig,
    stats: dict,
) -> list[str]:
    """生成指令包的使用说明（Markdown）"""
    ns = config.namespace
    p = config.param_objective
    t = config.temp_objective
    c = config.control_objective
    default_octaves = min(noise.octaves, config.max_octaves)
    surface_end = area.origin_x + area.width - 1
    depth_end = area.origin_z + area.depth - 1

    lines = [
        f"# {config.pack_name}",
        "",
        "本行为包由 `rdm-berlin-noise.py` 自动生成，适用于《我的世界：基岩版》1.20 及以上版本。",
        "指令会读取计分板中的柏林噪声参数，逐列计算地形高度并放置方块。",
        "",
        "## 一、安装",
        "",
        "1. 把本文件夹整体放入游戏目录的 `development_behavior_packs`；",
        "2. 或在上一级目录将本文件夹压缩为 `.mcpack` 后双击导入；",
        "3. 在世界设置中启用该行为包，并开启“作弊”；",
        f"4. 进入世界后执行 `/function {ns}/init` 初始化计分板与常量。",
        "",
        "## 二、使用流程",
        "",
        f"1. （可选）执行 `/function {ns}/defaults` 写入默认噪声参数；",
        f"2. 用 `/scoreboard players set #seed {p} 12345` 这类指令修改参数；",
        f"   - 直接查看参数：`/scoreboard objectives setdisplay sidebar {p}`；",
        f"3. 执行 `/function {ns}/start` 开始生成，物品栏上方会显示进度；",
        "   - 生成时请站在区域附近，保证目标区块已加载，否则 setblock 会失败；",
        f"4. 需要中断时执行 `/function {ns}/stop`；",
        f"5. 再次执行 `start` 会从第一列重新生成（可用于换参数重新刷地形）。",
        "",
        "## 三、噪声参数（参数计分板 `" + p + "`）",
        "",
        "| 假玩家名 | 含义 | 允许范围 | 生成时默认 |",
        "| --- | --- | --- | --- |",
        f"| `#seed` | 随机种子 | 32 位整数 | {noise.seed} |",
        f"| `#octaves` | 倍频数（叠加的噪声层数） | 1~{config.max_octaves} | {default_octaves} |",
        f"| `#scale` | 网格尺寸：每多少方块一个噪声格点 | 1~4096 | {noise.scale} |",
        f"| `#lacunarity` | 频率倍增（百分比，200 表示每层 ×2） | 10~400 | {noise.lacunarity} |",
        f"| `#persistence` | 振幅衰减（百分比，50 表示每层 ×0.5） | 0~100 | {noise.persistence} |",
        f"| `#amplitude` | 基础振幅（方块） | 0~128 | {noise.amplitude} |",
        f"| `#base_height` | 基准高度（未叠加噪声时的高度） | {area.min_y}~{area.max_y} | {noise.base_height} |",
        "",
        "修改示例：",
        "",
        "```",
        f"/scoreboard players set #octaves {p} 3",
        f"/scoreboard players set #scale {p} 24",
        f"/scoreboard players set #base_height {p} 40",
        "```",
        "",
        f"临时运算使用 `{t}`，控制状态使用 `{c}`，一般无需手动修改。",
        "",
        "## 四、地形区域与方块（生成时已固定）",
        "",
        f"- 区域：X `{area.origin_x}~{surface_end}`（宽 {area.width}），Z `{area.origin_z}~{depth_end}`（深 {area.depth}）",
        f"- 高度：Y `{area.min_y}~{area.max_y}`，水平面 Y=`{area.sea_level}`"
        + ("（低于最低 Y，因此不生成水）" if area.sea_level < area.min_y else ""),
        f"- 方块：深层 `{blocks.filler}`，过渡层 `{blocks.subsurface}`（厚 {blocks.subsurface_thickness}），"
        f"表层 `{blocks.surface}`，液体 `{blocks.liquid}`",
        f"- 是否清空地形上方：{'是' if config.clear_above else '否（保留原有方块）'}",
        f"- 每刻处理列数：{config.columns_per_tick}；最多展开倍频：{config.max_octaves}",
        "",
        "## 五、运行开销（本次生成）",
        "",
        f"- 共 {stats['columns']} 列，预计 {stats['ticks']} 刻（约 {stats['seconds']} 秒）完成；",
        f"- 文件 {stats['files']} 个，指令总数 {stats['commands']} 条；",
        f"- 每刻约执行 {stats['commands_per_tick']} 条指令。",
        "",
        "区域或倍频越大，生成的指令越多；若游戏卡顿，可减少区域、倍频数，",
        "或重新生成本包时调低“每刻处理列数”。",
        "",
        "## 六、原理与限制",
        "",
        "1. 计分板只有 32 位整数，因此程序用 1/1024 的定点数实现平滑插值与振幅衰减；",
        "2. 哈希只取格点坐标低 8 位，所以地形每 256 个噪声格点循环一次（256 × 网格尺寸 方块）；",
        "3. 梯度固定为 8 个方向，避免使用三角函数；",
        "4. 方块只支持方块 ID 字符串，不支持带方块状态的写法；",
        "5. 区域坐标已写进指令，改区域需要重新生成指令包；",
        "6. 生成会直接修改世界方块，请先备份或在空区域试跑；",
        "7. 生成时目标区块必须已加载，否则对应的 setblock 会失败。",
        "",
        "生成器：`rdm-berlin-noise.py`（RDTM-DevelopmentTools）",
    ]
    return lines



def build_command_pack(
    noise: NoiseParams,
    area: TerrainArea,
    blocks: BlockSet,
    config: CommandPackConfig,
) -> dict:
    """
    生成完整的基岩版行为包（指令包）。

    :return: 统计信息字典
    """
    validate_noise(noise)
    validate_area(area)
    validate_blocks(blocks)
    validate_pack_config(config)

    output_dir = os.path.abspath(config.output_dir)
    functions_dir = os.path.join(output_dir, "functions", config.namespace)
    os.makedirs(functions_dir, exist_ok=True)

    namespace = config.namespace
    counts: dict[str, int] = {}
    file_count = 0

    def write_function(name: str, lines: list[str]) -> None:
        nonlocal file_count
        path = os.path.join(output_dir, "functions", *name.split("/")) + ".mcfunction"
        write_text_file(path, lines)
        counts[name] = count_commands(lines)
        file_count += 1

    total = area.columns
    pad = max(3, len(str(total - 1)))
    column_names: list[str] = []

    for index in range(total):
        world_x = area.origin_x + index % area.width
        world_z = area.origin_z + index // area.width
        name = f"col_{index:0{pad}d}"
        column_names.append(name)
        write_function(
            f"{namespace}/{name}",
            build_column_function(index, world_x, world_z, area, blocks, config),
        )

    write_function(f"{namespace}/init", build_init_function(area, config))
    write_function(f"{namespace}/defaults", build_defaults_function(noise, config))
    write_function(f"{namespace}/start", build_start_function(area, config))
    write_function(f"{namespace}/stop", build_stop_function(config))
    write_function(f"{namespace}/step", build_step_function(area, config, column_names))
    write_function(f"{namespace}/tick", build_tick_function(area, config))
    write_function(f"{namespace}/noise_column", build_noise_column_function(config))
    write_function(
        f"{namespace}/noise_oct",
        build_octave_function(config.temp_objective, config.param_objective),
    )

    write_text_file(
        os.path.join(output_dir, "manifest.json"),
        [json.dumps(build_manifest(config), ensure_ascii=False, indent=2)],
    )
    write_text_file(
        os.path.join(output_dir, "tick.json"),
        [json.dumps({"values": [f"{namespace}/tick"]}, ensure_ascii=False, indent=2)],
    )

    ticks = (total + config.columns_per_tick - 1) // config.columns_per_tick
    column_commands = sum(counts[f"{namespace}/{name}"] for name in column_names)
    commands_per_tick = int(
        counts[f"{namespace}/tick"]
        + config.columns_per_tick
        * (
            counts[f"{namespace}/step"]
            + column_commands / max(1, total)
            + counts[f"{namespace}/noise_column"]
            + config.max_octaves * counts[f"{namespace}/noise_oct"]
        )
    )

    stats = {
        "output_dir": output_dir,
        "functions_dir": functions_dir,
        "columns": total,
        "ticks": ticks,
        "seconds": round(ticks / 20.0, 2),
        "files": file_count + 2,  # 函数文件 + manifest.json + tick.json
        "commands": sum(counts.values()),
        "commands_per_tick": commands_per_tick,
    }

    write_text_file(
        os.path.join(output_dir, "使用说明.md"),
        build_readme(noise, area, blocks, config, stats),
    )
    stats["files"] += 1
    stats["readme"] = os.path.join(output_dir, "使用说明.md")
    return stats


def describe_pack(stats: dict, noise: NoiseParams, area: TerrainArea, config: CommandPackConfig) -> str:
    ns = config.namespace
    note = ""
    if noise.octaves > config.max_octaves:
        note = (
            f"\n  注意：默认倍频数 {noise.octaves} 超过指令展开上限 {config.max_octaves}，"
            f"defaults 函数会写入 {config.max_octaves}。"
        )
    return (
        f"指令包已生成：{stats['output_dir']}\n"
        f"  区域：X {area.origin_x}~{area.origin_x + area.width - 1}，"
        f"Z {area.origin_z}~{area.origin_z + area.depth - 1}，Y {area.min_y}~{area.max_y}\n"
        f"  共 {stats['columns']} 列，预计 {stats['ticks']} 刻（约 {stats['seconds']} 秒）完成\n"
        f"  文件 {stats['files']} 个，指令 {stats['commands']} 条，"
        f"每刻约执行 {stats['commands_per_tick']} 条\n"
        f"  使用步骤：\n"
        f"    1. 启用行为包并开启作弊后，执行 /function {ns}/init\n"
        f"    2. （可选）执行 /function {ns}/defaults 写入默认参数\n"
        f"    3. 用 /scoreboard players set #seed {config.param_objective} <数值> 等指令修改参数\n"
        f"    4. 执行 /function {ns}/start 开始生成，/function {ns}/stop 停止\n"
        f"  详细说明见：{stats['readme']}\n"
        f"  默认参数：种子 {noise.seed}，倍频 {noise.octaves}（指令最多 {config.max_octaves}），"
        f"网格 {noise.scale}，频率倍增 {noise.lacunarity}%，振幅衰减 {noise.persistence}%，"
        f"振幅 {noise.amplitude}，基准高度 {noise.base_height}{note}"
    )


# ==========================================================================
# 六、交互式输入与命令行入口
# ==========================================================================


def default_structure_path() -> str:
    return os.path.join(BASE_DIR, "perlin_terrain.mcstructure")


def default_pack_dir() -> str:
    return os.path.join(BASE_DIR, "柏林噪声指令包")


def _ask(prompt: str, default, castvar:Callable=str, minimum=None, maximum=None):
    """循环询问一个值，直接回车使用默认值"""
    while True:
        raw = input(f"{prompt}（默认 {default}）：").strip()
        if not raw:
            return default
        try:
            value = castvar(raw)
        except Exception:
            print("  输入格式有误，请重新输入。")
            continue
        if (minimum is not None and value < minimum) or (
            maximum is not None and value > maximum
        ):
            print(f"  数值需在 {minimum}~{maximum} 之间。")
            continue
        return value


def _ask_bool(prompt: str, default: bool) -> bool:
    hint = "y/n，默认 y" if default else "y/n，默认 n"
    while True:
        raw = input(f"{prompt}（{hint}）：").strip().lower()
        if not raw:
            return default
        if raw in ("y", "yes", "1", "是", "true"):
            return True
        if raw in ("n", "no", "0", "否", "false"):
            return False
        print("  请输入 y 或 n。")


def _ask_text(prompt: str, default: str) -> str:
    raw = input(f"{prompt}（默认 {default}）：").strip()
    return raw or default


def prompt_noise(noise: NoiseParams, max_octaves: int = MAX_OCTAVES) -> NoiseParams:
    """交互式询问噪声参数"""
    print("\n—— 柏林噪声参数 ——")
    noise.seed = _ask("随机种子", noise.seed, int, -(2 ** 31), 2 ** 31 - 1)
    noise.octaves = _ask(f"倍频数（叠加层数，1~{max_octaves}）", noise.octaves, int, 1, max_octaves)
    noise.scale = _ask("网格尺寸（每多少方块一个噪声格点，1~4096）", noise.scale, int, 1, 4096)
    noise.lacunarity = _ask(
        "频率倍增（百分比，200 表示每层频率 ×2，10~400）", noise.lacunarity, int, 10, 400
    )
    noise.persistence = _ask(
        "振幅衰减（百分比，50 表示每层振幅 ×0.5，0~100）", noise.persistence, int, 0, 100
    )
    noise.amplitude = _ask("基础振幅（方块，0~128）", noise.amplitude, int, 0, 128)
    noise.base_height = _ask("基准高度（未叠加噪声时的高度）", noise.base_height, int, -2048, 2048)
    return noise


def prompt_area(area: TerrainArea) -> TerrainArea:
    """交互式询问地形区域"""
    print("\n—— 地形区域 ——")
    area.width = _ask(f"X 方向列数（1~{MAX_SIZE}）", area.width, int, 1, MAX_SIZE)
    area.depth = _ask(f"Z 方向列数（1~{MAX_SIZE}）", area.depth, int, 1, MAX_SIZE)
    area.origin_x = _ask("起始 X 坐标", area.origin_x, int, -30000000, 30000000)
    area.origin_z = _ask("起始 Z 坐标", area.origin_z, int, -30000000, 30000000)
    area.min_y = _ask("最低 Y（-64~318）", area.min_y, int, -64, 318)
    area.max_y = _ask(
        "最高 Y（需高于最低 Y，高度不超过 256）",
        max(area.max_y, area.min_y + 1),
        int,
        area.min_y + 1,
        min(319, area.min_y + MAX_HEIGHT - 1),
    )
    sea_default = max(area.min_y - 1, min(area.sea_level, area.max_y))
    area.sea_level = _ask(
        f"水平面高度（{area.min_y - 1}~{area.max_y}，填 {area.min_y - 1} 表示不生成水）",
        sea_default,
        int,
        area.min_y - 1,
        area.max_y,
    )
    return area


def prompt_blocks(blocks: BlockSet) -> BlockSet:
    """交互式询问方块配置"""
    print("\n—— 方块配置（方块 ID，不支持方块状态） ——")
    blocks.filler = _ask_text("深层填充方块", blocks.filler)
    blocks.subsurface = _ask_text("过渡层方块", blocks.subsurface)
    blocks.surface = _ask_text("表层方块", blocks.surface)
    blocks.liquid = _ask_text("液体方块", blocks.liquid)
    blocks.air = _ask_text("空气方块", blocks.air)
    blocks.subsurface_thickness = _ask(
        "过渡层厚度（0~16，0 表示不生成过渡层）", blocks.subsurface_thickness, int, 0, 16
    )
    return blocks


def _warn_base_height(noise: NoiseParams, area: TerrainArea) -> None:
    if not (area.min_y <= noise.base_height <= area.max_y):
        print(
            f"  提示：基准高度 {noise.base_height} 不在区域 Y 范围 "
            f"{area.min_y}~{area.max_y} 内，生成时会被自动裁剪。"
        )


def interactive_structure() -> None:
    """交互式生成结构文件"""
    print("\n===== 生成地形结构文件（.mcstructure） =====")
    output_path = _ask_text("输出文件路径", default_structure_path())
    noise = prompt_noise(NoiseParams())
    area = prompt_area(TerrainArea())
    blocks = prompt_blocks(BlockSet())
    fill_air = _ask_bool("是否用空气填充地形上方（否则保留结构空位）", True)
    _warn_base_height(noise, area)

    try:
        stats = generate_structure_file(noise, area, blocks, output_path, fill_air)
    except (ValueError, OSError) as exc:
        print(f"\n生成失败：{exc}")
        return

    print("\n" + describe_structure(stats, noise, area))
    print("\n提示：把 .mcstructure 放入行为包的 structures 文件夹，")
    print("      或在游戏内用结构方块（结构名去掉 .mcstructure 后缀）加载粘贴。")
    print("      结构名建议只使用英文字母、数字、下划线或连字符。")


def interactive_commands() -> None:
    """交互式生成指令包"""
    print("\n===== 生成地形指令包（基岩版行为包） =====")
    output_dir = _ask_text("输出文件夹", default_pack_dir())
    config = CommandPackConfig(output_dir=output_dir)

    print("\n—— 计分板与函数命名 ——")
    config.namespace = _ask_text("函数命名空间", config.namespace)
    config.param_objective = _ask_text("噪声参数计分板名称", config.param_objective)
    config.temp_objective = _ask_text("临时运算计分板名称", config.temp_objective)
    config.control_objective = _ask_text("进度控制计分板名称", config.control_objective)
    config.max_octaves = _ask(
        f"最多展开的倍频数（1~{MAX_OCTAVES}）", config.max_octaves, int, 1, MAX_OCTAVES
    )
    config.columns_per_tick = _ask(
        "每刻处理列数（1~16，越大生成越快但越卡）", config.columns_per_tick, int, 1, 16
    )
    config.clear_above = _ask_bool("是否清除地形上方的原有方块（改为空气）", config.clear_above)

    default_noise = NoiseParams(octaves=min(NoiseParams().octaves, config.max_octaves))
    noise = prompt_noise(default_noise, config.max_octaves)
    area = prompt_area(TerrainArea())
    blocks = prompt_blocks(BlockSet())
    _warn_base_height(noise, area)

    if os.path.isdir(output_dir) and os.listdir(output_dir):
        if not _ask_bool("输出文件夹已存在且非空，是否继续写入（同名文件将被覆盖）", True):
            print("已取消。")
            return

    try:
        stats = build_command_pack(noise, area, blocks, config)
    except (ValueError, OSError) as exc:
        print(f"\n生成失败：{exc}")
        return

    print("\n" + describe_pack(stats, noise, area, config))


def interactive() -> None:
    """交互式主菜单"""
    print("=" * 64)
    print("  基岩版柏林噪声（Perlin Noise）地形生成工具")
    print("=" * 64)
    print("  1. 生成地形结构文件（.mcstructure）")
    print("  2. 生成地形指令包（基岩版行为包，指令读取计分板参数生成地形）")
    choice = _ask("请选择功能", 1, int, 1, 2)
    if choice == 1:
        interactive_structure()
    else:
        interactive_commands()



def _add_noise_arguments(parser: argparse.ArgumentParser) -> None:
    defaults = NoiseParams()
    parser.add_argument("--seed", type=int, default=defaults.seed, help="随机种子")
    parser.add_argument("--octaves", type=int, default=defaults.octaves, help="倍频数（1~6）")
    parser.add_argument("--scale", type=int, default=defaults.scale, help="基础网格尺寸（方块/格点）")
    parser.add_argument("--lacunarity", type=int, default=defaults.lacunarity, help="频率倍增（百分比）")
    parser.add_argument("--persistence", type=int, default=defaults.persistence, help="振幅衰减（百分比）")
    parser.add_argument("--amplitude", type=int, default=defaults.amplitude, help="基础振幅（方块）")
    parser.add_argument("--base-height", type=int, default=defaults.base_height, help="基准高度")


def _add_area_arguments(parser: argparse.ArgumentParser) -> None:
    defaults = TerrainArea()
    parser.add_argument("--width", type=int, default=defaults.width, help="X 方向列数")
    parser.add_argument("--depth", type=int, default=defaults.depth, help="Z 方向列数")
    parser.add_argument("--origin-x", type=int, default=defaults.origin_x, help="起始 X 坐标")
    parser.add_argument("--origin-z", type=int, default=defaults.origin_z, help="起始 Z 坐标")
    parser.add_argument("--min-y", type=int, default=defaults.min_y, help="最低 Y")
    parser.add_argument("--max-y", type=int, default=defaults.max_y, help="最高 Y")
    parser.add_argument("--sea-level", type=int, default=defaults.sea_level, help="水平面高度（低于最低 Y 表示不生成水）")


def _add_block_arguments(parser: argparse.ArgumentParser) -> None:
    defaults = BlockSet()
    parser.add_argument("--filler", default=defaults.filler, help="深层填充方块")
    parser.add_argument("--subsurface", default=defaults.subsurface, help="过渡层方块")
    parser.add_argument("--surface", default=defaults.surface, help="表层方块")
    parser.add_argument("--liquid", default=defaults.liquid, help="液体方块")
    parser.add_argument("--air", default=defaults.air, help="空气方块")
    parser.add_argument(
        "--subsurface-thickness",
        type=int,
        default=defaults.subsurface_thickness,
        help="过渡层厚度（0 表示不生成）",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rdm-berlin-noise.py",
        description="《我的世界：基岩版》柏林噪声地形生成工具（不填子命令时进入交互模式）",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="mode", metavar="{structure,commands}")

    structure = subparsers.add_parser(
        "structure",
        help="生成 .mcstructure 地形结构文件",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    structure.add_argument("--out", default=default_structure_path(), help="输出文件路径")
    structure.add_argument(
        "--structure-void",
        action="store_true",
        help="地形上方使用结构空位而不是空气",
    )
    _add_noise_arguments(structure)
    _add_area_arguments(structure)
    _add_block_arguments(structure)

    commands = subparsers.add_parser(
        "commands",
        help="生成基岩版地形指令包",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    commands.add_argument("--out", default=default_pack_dir(), help="输出文件夹")
    commands.add_argument("--namespace", default="rdm_noise", help="函数命名空间")
    commands.add_argument("--param-objective", default="rdm_noise", help="噪声参数计分板")
    commands.add_argument("--temp-objective", default="rdm_tmp", help="临时运算计分板")
    commands.add_argument("--control-objective", default="rdm_ctrl", help="进度控制计分板")
    commands.add_argument("--max-octaves", type=int, default=4, help="最多展开的倍频数（1~6）")
    commands.add_argument("--columns-per-tick", type=int, default=4, help="每刻处理列数（1~16）")
    commands.add_argument("--clear-above", action="store_true", help="清除地形上方的原有方块")
    _add_noise_arguments(commands)
    _add_area_arguments(commands)
    _add_block_arguments(commands)

    return parser


def _params_from_args(args: argparse.Namespace) -> tuple[NoiseParams, TerrainArea, BlockSet]:
    noise = NoiseParams(
        seed=args.seed,
        octaves=args.octaves,
        scale=args.scale,
        lacunarity=args.lacunarity,
        persistence=args.persistence,
        amplitude=args.amplitude,
        base_height=args.base_height,
    )
    area = TerrainArea(
        width=args.width,
        depth=args.depth,
        origin_x=args.origin_x,
        origin_z=args.origin_z,
        min_y=args.min_y,
        max_y=args.max_y,
        sea_level=args.sea_level,
    )
    blocks = BlockSet(
        filler=args.filler,
        subsurface=args.subsurface,
        surface=args.surface,
        liquid=args.liquid,
        air=args.air,
        subsurface_thickness=args.subsurface_thickness,
    )
    return noise, area, blocks


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.mode is None:
        try:
            interactive()
        except (KeyboardInterrupt, EOFError):
            print("\n已退出。")
        return 0

    noise, area, blocks = _params_from_args(args)
    try:
        if args.mode == "structure":
            stats = generate_structure_file(
                noise, area, blocks, args.out, not args.structure_void
            )
            print(describe_structure(stats, noise, area))
        else:
            config = CommandPackConfig(
                output_dir=args.out,
                namespace=args.namespace,
                param_objective=args.param_objective,
                temp_objective=args.temp_objective,
                control_objective=args.control_objective,
                max_octaves=args.max_octaves,
                columns_per_tick=args.columns_per_tick,
                clear_above=args.clear_above,
            )
            stats = build_command_pack(noise, area, blocks, config)
            print(describe_pack(stats, noise, area, config))
    except (ValueError, OSError) as exc:
        print(f"生成失败：{exc}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

