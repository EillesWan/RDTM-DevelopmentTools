# 计算当前列 #x、#z 的分形柏林噪声，结果保存在 #acc（单位：1/1024 方块）
scoreboard players set #acc tn_tmp 0
scoreboard players operation #freq tn_tmp = #scale tn_params
execute if score #freq tn_tmp matches ..0 run scoreboard players set #freq tn_tmp 1
scoreboard players operation #amp tn_tmp = #amplitude tn_params
scoreboard players operation #seed8 tn_tmp = #seed tn_params
scoreboard players operation #seed8 tn_tmp %= #k256 tn_tmp
execute if score #seed8 tn_tmp matches ..-1 run scoreboard players operation #seed8 tn_tmp += #k256 tn_tmp
scoreboard players operation #s37 tn_tmp = #seed8 tn_tmp
scoreboard players operation #s37 tn_tmp *= #k37 tn_tmp
execute if score #octaves tn_params matches 1.. run function tn_noise/noise_oct
execute if score #octaves tn_params matches 2.. run function tn_noise/noise_oct
execute if score #octaves tn_params matches 3.. run function tn_noise/noise_oct
execute if score #octaves tn_params matches 4.. run function tn_noise/noise_oct
execute if score #octaves tn_params matches 5.. run function tn_noise/noise_oct
execute if score #octaves tn_params matches 6.. run function tn_noise/noise_oct
