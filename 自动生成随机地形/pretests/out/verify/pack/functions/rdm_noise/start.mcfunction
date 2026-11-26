# 参数校验与启动（重复执行会重置进度）
execute if score #octaves rdm_noise matches ..0 run scoreboard players set #octaves rdm_noise 1
execute if score #octaves rdm_noise matches 5.. run scoreboard players set #octaves rdm_noise 4
execute if score #scale rdm_noise matches ..0 run scoreboard players set #scale rdm_noise 1
execute if score #scale rdm_noise matches 4097.. run scoreboard players set #scale rdm_noise 4096
execute if score #lacunarity rdm_noise matches ..9 run scoreboard players set #lacunarity rdm_noise 10
execute if score #lacunarity rdm_noise matches 401.. run scoreboard players set #lacunarity rdm_noise 400
execute if score #persistence rdm_noise matches ..-1 run scoreboard players set #persistence rdm_noise 0
execute if score #persistence rdm_noise matches 101.. run scoreboard players set #persistence rdm_noise 100
execute if score #amplitude rdm_noise matches ..-1 run scoreboard players set #amplitude rdm_noise 0
execute if score #amplitude rdm_noise matches 129.. run scoreboard players set #amplitude rdm_noise 128
execute if score #base_height rdm_noise matches ..-9 run scoreboard players set #base_height rdm_noise -8
execute if score #base_height rdm_noise matches 24.. run scoreboard players set #base_height rdm_noise 23
scoreboard players set #cursor rdm_ctrl 0
scoreboard players set #notified rdm_ctrl 0
scoreboard players set #running rdm_ctrl 1
