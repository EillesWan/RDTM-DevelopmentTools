# 参数校验与启动（重复执行会重置进度）
execute if score #octaves tk_p matches ..0 run scoreboard players set #octaves tk_p 1
execute if score #octaves tk_p matches 4.. run scoreboard players set #octaves tk_p 3
execute if score #scale tk_p matches ..0 run scoreboard players set #scale tk_p 1
execute if score #scale tk_p matches 4097.. run scoreboard players set #scale tk_p 4096
execute if score #lacunarity tk_p matches ..9 run scoreboard players set #lacunarity tk_p 10
execute if score #lacunarity tk_p matches 401.. run scoreboard players set #lacunarity tk_p 400
execute if score #persistence tk_p matches ..-1 run scoreboard players set #persistence tk_p 0
execute if score #persistence tk_p matches 101.. run scoreboard players set #persistence tk_p 100
execute if score #amplitude tk_p matches ..-1 run scoreboard players set #amplitude tk_p 0
execute if score #amplitude tk_p matches 129.. run scoreboard players set #amplitude tk_p 128
execute if score #base_height tk_p matches ..-11 run scoreboard players set #base_height tk_p -10
execute if score #base_height tk_p matches 16.. run scoreboard players set #base_height tk_p 15
scoreboard players set #cursor tk_c 0
scoreboard players set #notified tk_c 0
scoreboard players set #running tk_c 1
