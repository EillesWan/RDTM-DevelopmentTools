# 第 3 列：x=13, z=20
scoreboard players set #x tk_t 13
scoreboard players set #z tk_t 20
function tn_keep/noise_column
scoreboard players operation #h tk_t = #base_height tk_p
scoreboard players operation #h tk_t *= #k1024 tk_t
scoreboard players operation #h tk_t += #acc tk_t
scoreboard players operation #h tk_t += #k512 tk_t
scoreboard players operation #h tk_t /= #k1024 tk_t
execute if score #h tk_t matches ..-11 run scoreboard players set #h tk_t -10
execute if score #h tk_t matches 16.. run scoreboard players set #h tk_t 15
execute if score #h tk_t matches -10.. run setblock 13 -10 20 stone
execute if score #h tk_t matches -9.. run setblock 13 -9 20 stone
execute if score #h tk_t matches -8.. run setblock 13 -8 20 stone
execute if score #h tk_t matches -7.. run setblock 13 -7 20 stone
execute if score #h tk_t matches -6.. run setblock 13 -6 20 stone
execute if score #h tk_t matches -5.. run setblock 13 -5 20 stone
execute if score #h tk_t matches -4.. run setblock 13 -4 20 stone
execute if score #h tk_t matches -3.. run setblock 13 -3 20 stone
execute if score #h tk_t matches -2.. run setblock 13 -2 20 stone
execute if score #h tk_t matches -1.. run setblock 13 -1 20 stone
execute if score #h tk_t matches 0.. run setblock 13 0 20 stone
execute if score #h tk_t matches 1.. run setblock 13 1 20 stone
execute if score #h tk_t matches 2.. run setblock 13 2 20 stone
execute if score #h tk_t matches 3.. run setblock 13 3 20 stone
execute if score #h tk_t matches 4.. run setblock 13 4 20 stone
execute if score #h tk_t matches 5.. run setblock 13 5 20 stone
execute if score #h tk_t matches 6.. run setblock 13 6 20 stone
execute if score #h tk_t matches 7.. run setblock 13 7 20 stone
execute if score #h tk_t matches 8.. run setblock 13 8 20 stone
execute if score #h tk_t matches 9.. run setblock 13 9 20 stone
execute if score #h tk_t matches 10.. run setblock 13 10 20 stone
execute if score #h tk_t matches 11.. run setblock 13 11 20 stone
execute if score #h tk_t matches 12.. run setblock 13 12 20 stone
execute if score #h tk_t matches 13.. run setblock 13 13 20 stone
execute if score #h tk_t matches 14.. run setblock 13 14 20 stone
execute if score #h tk_t matches 15.. run setblock 13 15 20 stone
execute if score #h tk_t matches -10 run setblock 13 -10 20 grass_block
execute if score #h tk_t matches -9 run setblock 13 -9 20 grass_block
execute if score #h tk_t matches -8 run setblock 13 -8 20 grass_block
execute if score #h tk_t matches -7 run setblock 13 -7 20 grass_block
execute if score #h tk_t matches -6 run setblock 13 -6 20 grass_block
execute if score #h tk_t matches -5 run setblock 13 -5 20 grass_block
execute if score #h tk_t matches -4 run setblock 13 -4 20 grass_block
execute if score #h tk_t matches -3 run setblock 13 -3 20 grass_block
execute if score #h tk_t matches -2 run setblock 13 -2 20 grass_block
execute if score #h tk_t matches -1 run setblock 13 -1 20 grass_block
execute if score #h tk_t matches 0 run setblock 13 0 20 grass_block
execute if score #h tk_t matches 1 run setblock 13 1 20 grass_block
execute if score #h tk_t matches 2 run setblock 13 2 20 grass_block
execute if score #h tk_t matches 3 run setblock 13 3 20 grass_block
execute if score #h tk_t matches 4 run setblock 13 4 20 grass_block
execute if score #h tk_t matches 5 run setblock 13 5 20 grass_block
execute if score #h tk_t matches 6 run setblock 13 6 20 grass_block
execute if score #h tk_t matches 7 run setblock 13 7 20 grass_block
execute if score #h tk_t matches 8 run setblock 13 8 20 grass_block
execute if score #h tk_t matches 9 run setblock 13 9 20 grass_block
execute if score #h tk_t matches 10 run setblock 13 10 20 grass_block
execute if score #h tk_t matches 11 run setblock 13 11 20 grass_block
execute if score #h tk_t matches 12 run setblock 13 12 20 grass_block
execute if score #h tk_t matches 13 run setblock 13 13 20 grass_block
execute if score #h tk_t matches 14 run setblock 13 14 20 grass_block
execute if score #h tk_t matches 15 run setblock 13 15 20 grass_block
execute if score #h tk_t matches ..-10 run setblock 13 -9 20 water
execute if score #h tk_t matches ..-9 run setblock 13 -8 20 water
execute if score #h tk_t matches ..-8 run setblock 13 -7 20 water
execute if score #h tk_t matches ..-7 run setblock 13 -6 20 water
execute if score #h tk_t matches ..-6 run setblock 13 -5 20 water
execute if score #h tk_t matches ..-5 run setblock 13 -4 20 water
execute if score #h tk_t matches ..-4 run setblock 13 -3 20 water
execute if score #h tk_t matches ..-3 run setblock 13 -2 20 water
execute if score #h tk_t matches ..-2 run setblock 13 -1 20 water
execute if score #h tk_t matches ..-1 run setblock 13 0 20 water
execute if score #h tk_t matches ..0 run setblock 13 1 20 water
execute if score #h tk_t matches ..1 run setblock 13 2 20 water
execute if score #h tk_t matches ..2 run setblock 13 3 20 water
execute if score #h tk_t matches ..3 run setblock 13 4 20 water
execute if score #h tk_t matches ..4 run setblock 13 5 20 water
execute if score #h tk_t matches ..5 run setblock 13 6 20 water
execute if score #h tk_t matches ..6 run setblock 13 7 20 water
execute if score #h tk_t matches ..7 run setblock 13 8 20 water
