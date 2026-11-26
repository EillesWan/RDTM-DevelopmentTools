# 计算当前列 #x、#z 的分形柏林噪声，结果保存在 #acc（单位：1/1024 方块）
scoreboard players set #acc rdm_tmp 0
scoreboard players operation #freq rdm_tmp = #scale rdm_noise
scoreboard players operation #amp rdm_tmp = #amplitude rdm_noise
scoreboard players operation #seed8 rdm_tmp = #seed rdm_noise
scoreboard players operation #seed8 rdm_tmp %= #k256 rdm_tmp
execute if score #seed8 rdm_tmp matches ..-1 run scoreboard players operation #seed8 rdm_tmp += #k256 rdm_tmp
scoreboard players operation #s37 rdm_tmp = #seed8 rdm_tmp
scoreboard players operation #s37 rdm_tmp *= #k37 rdm_tmp
execute if score #octaves rdm_noise matches 1.. run function rdm_noise/noise_oct
execute if score #octaves rdm_noise matches 2.. run function rdm_noise/noise_oct
execute if score #octaves rdm_noise matches 3.. run function rdm_noise/noise_oct
execute if score #octaves rdm_noise matches 4.. run function rdm_noise/noise_oct
