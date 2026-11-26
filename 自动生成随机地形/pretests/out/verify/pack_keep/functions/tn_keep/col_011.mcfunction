# 第 11 列：x=13, z=22
scoreboard players set #x tk_t 13
scoreboard players set #z tk_t 22
function tn_keep/noise_column
scoreboard players operation #h tk_t = #base_height tk_p
scoreboard players operation #h tk_t *= #k1024 tk_t
scoreboard players operation #h tk_t += #acc tk_t
scoreboard players operation #h tk_t += #k512 tk_t
scoreboard players operation #h tk_t /= #k1024 tk_t
execute if score #h tk_t matches ..-11 run scoreboard players set #h tk_t -10
execute if score #h tk_t matches 16.. run scoreboard players set #h tk_t 15
execute if score #h tk_t matches -10.. run setblock 13 -10 22 stone
execute if score #h tk_t matches -9.. run setblock 13 -9 22 stone
execute if score #h tk_t matches -8.. run setblock 13 -8 22 stone
execute if score #h tk_t matches -7.. run setblock 13 -7 22 stone
execute if score #h tk_t matches -6.. run setblock 13 -6 22 stone
execute if score #h tk_t matches -5.. run setblock 13 -5 22 stone
execute if score #h tk_t matches -4.. run setblock 13 -4 22 stone
execute if score #h tk_t matches -3.. run setblock 13 -3 22 stone
execute if score #h tk_t matches -2.. run setblock 13 -2 22 stone
execute if score #h tk_t matches -1.. run setblock 13 -1 22 stone
execute if score #h tk_t matches 0.. run setblock 13 0 22 stone
execute if score #h tk_t matches 1.. run setblock 13 1 22 stone
execute if score #h tk_t matches 2.. run setblock 13 2 22 stone
execute if score #h tk_t matches 3.. run setblock 13 3 22 stone
execute if score #h tk_t matches 4.. run setblock 13 4 22 stone
execute if score #h tk_t matches 5.. run setblock 13 5 22 stone
execute if score #h tk_t matches 6.. run setblock 13 6 22 stone
execute if score #h tk_t matches 7.. run setblock 13 7 22 stone
execute if score #h tk_t matches 8.. run setblock 13 8 22 stone
execute if score #h tk_t matches 9.. run setblock 13 9 22 stone
execute if score #h tk_t matches 10.. run setblock 13 10 22 stone
execute if score #h tk_t matches 11.. run setblock 13 11 22 stone
execute if score #h tk_t matches 12.. run setblock 13 12 22 stone
execute if score #h tk_t matches 13.. run setblock 13 13 22 stone
execute if score #h tk_t matches 14.. run setblock 13 14 22 stone
execute if score #h tk_t matches 15.. run setblock 13 15 22 stone
execute if score #h tk_t matches -10 run setblock 13 -10 22 grass_block
execute if score #h tk_t matches -9 run setblock 13 -9 22 grass_block
execute if score #h tk_t matches -8 run setblock 13 -8 22 grass_block
execute if score #h tk_t matches -7 run setblock 13 -7 22 grass_block
execute if score #h tk_t matches -6 run setblock 13 -6 22 grass_block
execute if score #h tk_t matches -5 run setblock 13 -5 22 grass_block
execute if score #h tk_t matches -4 run setblock 13 -4 22 grass_block
execute if score #h tk_t matches -3 run setblock 13 -3 22 grass_block
execute if score #h tk_t matches -2 run setblock 13 -2 22 grass_block
execute if score #h tk_t matches -1 run setblock 13 -1 22 grass_block
execute if score #h tk_t matches 0 run setblock 13 0 22 grass_block
execute if score #h tk_t matches 1 run setblock 13 1 22 grass_block
execute if score #h tk_t matches 2 run setblock 13 2 22 grass_block
execute if score #h tk_t matches 3 run setblock 13 3 22 grass_block
execute if score #h tk_t matches 4 run setblock 13 4 22 grass_block
execute if score #h tk_t matches 5 run setblock 13 5 22 grass_block
execute if score #h tk_t matches 6 run setblock 13 6 22 grass_block
execute if score #h tk_t matches 7 run setblock 13 7 22 grass_block
execute if score #h tk_t matches 8 run setblock 13 8 22 grass_block
execute if score #h tk_t matches 9 run setblock 13 9 22 grass_block
execute if score #h tk_t matches 10 run setblock 13 10 22 grass_block
execute if score #h tk_t matches 11 run setblock 13 11 22 grass_block
execute if score #h tk_t matches 12 run setblock 13 12 22 grass_block
execute if score #h tk_t matches 13 run setblock 13 13 22 grass_block
execute if score #h tk_t matches 14 run setblock 13 14 22 grass_block
execute if score #h tk_t matches 15 run setblock 13 15 22 grass_block
execute if score #h tk_t matches ..-10 run setblock 13 -9 22 water
execute if score #h tk_t matches ..-9 run setblock 13 -8 22 water
execute if score #h tk_t matches ..-8 run setblock 13 -7 22 water
execute if score #h tk_t matches ..-7 run setblock 13 -6 22 water
execute if score #h tk_t matches ..-6 run setblock 13 -5 22 water
execute if score #h tk_t matches ..-5 run setblock 13 -4 22 water
execute if score #h tk_t matches ..-4 run setblock 13 -3 22 water
execute if score #h tk_t matches ..-3 run setblock 13 -2 22 water
execute if score #h tk_t matches ..-2 run setblock 13 -1 22 water
execute if score #h tk_t matches ..-1 run setblock 13 0 22 water
execute if score #h tk_t matches ..0 run setblock 13 1 22 water
execute if score #h tk_t matches ..1 run setblock 13 2 22 water
execute if score #h tk_t matches ..2 run setblock 13 3 22 water
execute if score #h tk_t matches ..3 run setblock 13 4 22 water
execute if score #h tk_t matches ..4 run setblock 13 5 22 water
execute if score #h tk_t matches ..5 run setblock 13 6 22 water
execute if score #h tk_t matches ..6 run setblock 13 7 22 water
execute if score #h tk_t matches ..7 run setblock 13 8 22 water
