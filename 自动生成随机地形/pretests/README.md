# pretests —— 开发过程中的验证文件

这里保存 `rdm-berlin-noise.py` 的核心测试与验证脚本，方便后续理解算法与做回归测试。

## 文件说明

| 文件 | 作用 |
| --- | --- |
| `prototype_noise.py` | 最初的噪声算法试验：统计不同倍频数、网格尺寸、振幅下的高度分布，用来确定正式程序的默认参数。 |
| `fake_bedrock.py` | 只支持本工具生成指令子集的“假基岩版”解释器：32 位计分板、向零截断的除法/取余、`execute if score`、`function`、`setblock`。 |
| `verify_outputs.py` | 端到端验证脚本：生成结构与指令包，逐方块比对；用多组参数/坐标核对 `#acc`；分别验证“清空上方”和“保留上方”两种模式。 |
| `out/verify/` | `verify_outputs.py` 生成的验证产物（结构文件 + 两个行为包），可直接打开查看。 |

## 运行验证

在项目根目录执行：

```powershell
.venv/Scripts/python.exe 自动生成随机地形/pretests/verify_outputs.py
```

看到“验证通过”即表示：

1. `.mcstructure` 中每个方块都与程序内的分层结果一致；
2. 生成的指令经解释器执行后，地形与结构文件逐方块一致；
3. 指令确实读取了计分板中的参数（验证时故意写入非默认值，并包含负坐标、负 Y、种子边界值等情况）。

> 注：Python 3.14 加载 `TrimMCStruct` 时可能输出一条 `mutf8.cmutf8` 的 GIL 警告，这是依赖库的问题，不影响生成与验证结果。
