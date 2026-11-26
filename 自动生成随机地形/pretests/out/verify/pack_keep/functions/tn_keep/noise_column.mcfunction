# 计算当前列 #x、#z 的分形柏林噪声，结果保存在 #acc（单位：1/1024 方块）
scoreboard players set #acc tk_t 0
scoreboard players operation #freq tk_t = #scale tk_p
execute if score #freq tk_t matches ..0 run scoreboard players set #freq tk_t 1
scoreboard players operation #amp tk_t = #amplitude tk_p
scoreboard players operation #seed8 tk_t = #seed tk_p
scoreboard players operation #seed8 tk_t %= #k256 tk_t
execute if score #seed8 tk_t matches ..-1 run scoreboard players operation #seed8 tk_t += #k256 tk_t
scoreboard players operation #s37 tk_t = #seed8 tk_t
scoreboard players operation #s37 tk_t *= #k37 tk_t
execute if score #octaves tk_p matches 1.. run function tn_keep/noise_oct
execute if score #octaves tk_p matches 2.. run function tn_keep/noise_oct
execute if score #octaves tk_p matches 3.. run function tn_keep/noise_oct
