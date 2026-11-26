# 参数校验与启动（重复执行会重置进度）
execute if score #octaves tn_params matches ..0 run scoreboard players set #octaves tn_params 1
execute if score #octaves tn_params matches 7.. run scoreboard players set #octaves tn_params 6
execute if score #scale tn_params matches ..0 run scoreboard players set #scale tn_params 1
execute if score #scale tn_params matches 4097.. run scoreboard players set #scale tn_params 4096
execute if score #lacunarity tn_params matches ..9 run scoreboard players set #lacunarity tn_params 10
execute if score #lacunarity tn_params matches 401.. run scoreboard players set #lacunarity tn_params 400
execute if score #persistence tn_params matches ..-1 run scoreboard players set #persistence tn_params 0
execute if score #persistence tn_params matches 101.. run scoreboard players set #persistence tn_params 100
execute if score #amplitude tn_params matches ..-1 run scoreboard players set #amplitude tn_params 0
execute if score #amplitude tn_params matches 129.. run scoreboard players set #amplitude tn_params 128
execute if score #base_height tn_params matches ..-9 run scoreboard players set #base_height tn_params -8
execute if score #base_height tn_params matches 24.. run scoreboard players set #base_height tn_params 23
scoreboard players set #cursor tn_ctrl 0
scoreboard players set #notified tn_ctrl 0
scoreboard players set #running tn_ctrl 1
