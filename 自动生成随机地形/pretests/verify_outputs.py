# -*- coding: utf-8 -*-

"""
端到端验证脚本：
    1. 用同一组参数生成 .mcstructure 与指令包；
    2. 读取结构文件，逐方块对比程序内的分层结果；
    3. 用 fake_bedrock.py 解释执行生成的指令，对比两种产物的地形是否一致，
       同时验证指令确实读取计分板参数（故意写入非默认值）。

运行方式（在项目根目录）：
    .venv/Scripts/python.exe 自动生成随机地形/pretests/verify_outputs.py
"""

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL_PATH = HERE.parent / "rdm-berlin-noise.py"
OUT_DIR = HERE / "out" / "verify"

sys.path.insert(0, str(HERE))
import fake_bedrock  # noqa: E402


def load_tool():
    spec = importlib.util.spec_from_file_location("rdm_berlin_noise_tool", TOOL_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


tool = load_tool()


def identifier(name: str) -> str:
    return name if ":" in name else "minecraft:" + name


def expected_column(noise, area, blocks, x, z):
    """返回 (高度, {(x,y,z): 方块标识})"""
    height = tool.clamp_height(tool.fractal_height(x, z, noise), area)
    result = {}
    for low, high, name in tool.column_block_ranges(height, area, blocks):
        for y in range(low, high + 1):
            result[(x, y, z)] = identifier(name)
    return height, result


def check_structure(noise, area, blocks):
    path = OUT_DIR / "structure" / "test.mcstructure"
    stats = tool.generate_structure_file(noise, area, blocks, str(path), True)

    with open(path, "rb") as file:
        structure = tool.Structure.load(file)
    assert structure.size == (area.width, area.height, area.depth), structure.size

    checked = 0
    for index_x in range(area.width):
        for index_z in range(area.depth):
            world_x = area.origin_x + index_x
            world_z = area.origin_z + index_z
            _, expected = expected_column(noise, area, blocks, world_x, world_z)
            for index_y in range(area.height):
                world_y = area.min_y + index_y
                got = structure.get_block((index_x, index_y, index_z)).get_identifier()
                want = expected.get((world_x, world_y, world_z), identifier(blocks.air))
                assert got == want, (world_x, world_y, world_z, got, want)
                checked += 1
    return stats, checked


def check_pack_references(functions: dict):
    for name, lines in functions.items():
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("function "):
                called = stripped[len("function "):]
                assert called in functions, f"{name} 调用了不存在的函数 {called}"


def check_noise_engine(pack_dir: Path, config) -> int:
    """直接调用 noise_column，核对多组参数/坐标下 #acc 与 Python 算法是否一致"""
    functions = fake_bedrock.load_functions(str(pack_dir))
    world = fake_bedrock.FakeWorld(functions)
    world.run(f"{config.namespace}/init")

    combos = [
        tool.NoiseParams(seed=0, octaves=1, scale=1, lacunarity=100, persistence=100,
                         amplitude=0, base_height=0),
        tool.NoiseParams(seed=-1, octaves=2, scale=1, lacunarity=200, persistence=50,
                         amplitude=128, base_height=-5),
        tool.NoiseParams(seed=-(2 ** 31), octaves=3, scale=5, lacunarity=150, persistence=75,
                         amplitude=1, base_height=100),
        tool.NoiseParams(seed=2 ** 31 - 1, octaves=4, scale=64, lacunarity=400, persistence=100,
                         amplitude=16, base_height=0),
        tool.NoiseParams(seed=42, octaves=6, scale=4096, lacunarity=400, persistence=100,
                         amplitude=128, base_height=0),
        tool.NoiseParams(seed=20231127, octaves=4, scale=16, lacunarity=200, persistence=50,
                         amplitude=16, base_height=32),
    ]
    coords = [(0, 0), (-1, -1), (255, 256), (-256, 257), (12345, -54321), (-30000000, 29999999)]

    checked = 0
    for noise in combos:
        for name, value in (
            ("#seed", noise.seed),
            ("#octaves", noise.octaves),
            ("#scale", noise.scale),
            ("#lacunarity", noise.lacunarity),
            ("#persistence", noise.persistence),
            ("#amplitude", noise.amplitude),
            ("#base_height", noise.base_height),
        ):
            world.set(name, config.param_objective, value)
        for world_x, world_z in coords:
            world.set("#x", config.temp_objective, world_x)
            world.set("#z", config.temp_objective, world_z)
            world.run(f"{config.namespace}/noise_column")
            got = world.get("#acc", config.temp_objective)
            want = tool.fractal_accumulator(world_x, world_z, noise)
            assert got == want, (noise, world_x, world_z, got, want)
            checked += 1
    return checked


def check_pack_keep_above(noise, area, blocks, config):
    """clear_above=False 的指令包：只填到地形顶部，不触碰上方原有方块"""
    stats = tool.build_command_pack(noise, area, blocks, config)
    pack_dir = Path(config.output_dir)
    functions = fake_bedrock.load_functions(str(pack_dir))
    check_pack_references(functions)

    world = fake_bedrock.FakeWorld(functions)
    world.run(f"{config.namespace}/init")
    world.run(f"{config.namespace}/defaults")
    world.run(f"{config.namespace}/start")

    ticks = 0
    while world.get("#running", config.control_objective) == 1:
        world.run(f"{config.namespace}/tick")
        ticks += 1
        assert ticks <= area.columns + 2

    touched = 0
    untouched = 0
    for index in range(area.columns):
        world_x = area.origin_x + index % area.width
        world_z = area.origin_z + index // area.width
        _, expected = expected_column(noise, area, blocks, world_x, world_z)
        for world_y in range(area.min_y, area.max_y + 1):
            raw = world.blocks.get((world_x, world_y, world_z))
            if (world_x, world_y, world_z) in expected:
                assert raw is not None, (world_x, world_y, world_z, "应被填充却没有")
                assert identifier(raw) == expected[(world_x, world_y, world_z)]
                touched += 1
            else:
                assert raw is None, (world_x, world_y, world_z, "清空模式关闭时不应放置方块")
                untouched += 1
    return stats, ticks, touched, untouched


def check_pack(noise, area, blocks, config):

    stats = tool.build_command_pack(noise, area, blocks, config)
    pack_dir = Path(config.output_dir)
    functions = fake_bedrock.load_functions(str(pack_dir))
    check_pack_references(functions)

    tick_json = json.loads((pack_dir / "tick.json").read_text(encoding="utf-8"))
    assert tick_json["values"] == [f"{config.namespace}/tick"]
    manifest = json.loads((pack_dir / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["format_version"] == 2
    assert manifest["modules"][0]["type"] == "data"

    world = fake_bedrock.FakeWorld(functions)
    world.run(f"{config.namespace}/init")
    world.run(f"{config.namespace}/defaults")

    overrides = {
        "#seed": 987654321,
        "#octaves": 99,
        "#scale": 7,
        "#lacunarity": 250,
        "#persistence": 40,
        "#amplitude": 10,
        "#base_height": 999,
    }
    for name, value in overrides.items():
        world.set(name, config.param_objective, value)

    world.run(f"{config.namespace}/start")
    assert world.get("#octaves", config.param_objective) == config.max_octaves
    assert world.get("#base_height", config.param_objective) == area.max_y

    used_noise = tool.NoiseParams(
        seed=overrides["#seed"],
        octaves=config.max_octaves,
        scale=overrides["#scale"],
        lacunarity=overrides["#lacunarity"],
        persistence=overrides["#persistence"],
        amplitude=overrides["#amplitude"],
        base_height=area.max_y,
    )

    ticks = 0
    while world.get("#running", config.control_objective) == 1:
        world.run(f"{config.namespace}/tick")
        ticks += 1
        assert ticks <= area.columns + 2, "生成未在预期刻数内结束"

    expected_ticks = (area.columns + config.columns_per_tick - 1) // config.columns_per_tick
    assert ticks == expected_ticks, (ticks, expected_ticks)
    assert world.get("#cursor", config.control_objective) == area.columns

    checked = 0
    for index in range(area.columns):
        world_x = area.origin_x + index % area.width
        world_z = area.origin_z + index // area.width
        _, expected = expected_column(used_noise, area, blocks, world_x, world_z)
        for world_y in range(area.min_y, area.max_y + 1):
            raw = world.blocks.get((world_x, world_y, world_z))
            assert raw is not None, (world_x, world_y, world_z, "该位置没有被指令填充")
            got = identifier(raw)
            want = expected.get((world_x, world_y, world_z), identifier(blocks.air))
            assert got == want, (world_x, world_y, world_z, got, want)
            checked += 1
    return stats, ticks, checked, len(functions)


def main() -> int:
    noise = tool.NoiseParams(
        seed=12345,
        octaves=3,
        scale=8,
        lacunarity=200,
        persistence=60,
        amplitude=12,
        base_height=28,
    )
    area = tool.TerrainArea(
        width=6,
        depth=5,
        origin_x=-3,
        origin_z=7,
        min_y=-8,
        max_y=23,
        sea_level=6,
    )
    blocks = tool.BlockSet(
        filler="stone",
        subsurface="dirt",
        surface="grass_block",
        liquid="water",
        air="air",
        subsurface_thickness=2,
    )
    config = tool.CommandPackConfig(
        output_dir=str(OUT_DIR / "pack"),
        namespace="tn_noise",
        param_objective="tn_params",
        temp_objective="tn_tmp",
        control_objective="tn_ctrl",
        max_octaves=6,
        columns_per_tick=3,
        clear_above=True,
    )

    keep_area = tool.TerrainArea(
        width=4,
        depth=3,
        origin_x=10,
        origin_z=20,
        min_y=-10,
        max_y=15,
        sea_level=8,
    )
    keep_blocks = tool.BlockSet(subsurface_thickness=0)
    keep_noise = tool.NoiseParams(
        seed=777,
        octaves=2,
        scale=4,
        lacunarity=180,
        persistence=70,
        amplitude=6,
        base_height=-2,
    )
    keep_config = tool.CommandPackConfig(
        output_dir=str(OUT_DIR / "pack_keep"),
        namespace="tn_keep",
        param_objective="tk_p",
        temp_objective="tk_t",
        control_objective="tk_c",
        max_octaves=3,
        columns_per_tick=2,
        clear_above=False,
    )

    struct_stats, struct_checked = check_structure(noise, area, blocks)
    pack_stats, ticks, pack_checked, function_count = check_pack(noise, area, blocks, config)
    engine_checked = check_noise_engine(Path(config.output_dir), config)
    keep_stats, keep_ticks, keep_touched, keep_untouched = check_pack_keep_above(
        keep_noise, keep_area, keep_blocks, keep_config
    )

    print("验证通过：")
    print(f"  结构文件：{struct_stats['path']}")
    print(f"    尺寸 {struct_stats['size']}，校验方块 {struct_checked} 个")
    print(f"  指令包：{pack_stats['output_dir']}")
    print(f"    函数 {function_count} 个，指令 {pack_stats['commands']} 条，耗时 {ticks} 刻")
    print(f"    校验方块 {pack_checked} 个（含负坐标、负 Y）")
    print(f"  噪声引擎：{engine_checked} 组参数×坐标与指令结果一致")
    print(f"  保留上方模式：{keep_stats['output_dir']}")
    print(f"    耗时 {keep_ticks} 刻，填充 {keep_touched} 格，确认未触碰 {keep_untouched} 格")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

