# 第 7 列：x=13, z=21
scoreboard players set #x tk_t 13
scoreboard players set #z tk_t 21
function tn_keep/noise_column
scoreboard players operation #h tk_t = #base_height tk_p
scoreboard players operation #h tk_t *= #k1024 tk_t
scoreboard players operation #h tk_t += #acc tk_t
scoreboard players operation #h tk_t += #k512 tk_t
scoreboard players operation #h tk_t /= #k1024 tk_t
execute if score #h tk_t matches ..-11 run scoreboard players set #h tk_t -10
execute if score #h tk_t matches 16.. run scoreboard players set #h tk_t 15
execute if score #h tk_t matches -10.. run setblock 13 -10 21 stone
execute if score #h tk_t matches -9.. run setblock 13 -9 21 stone
execute if score #h tk_t matches -8.. run setblock 13 -8 21 stone
execute if score #h tk_t matches -7.. run setblock 13 -7 21 stone
execute if score #h tk_t matches -6.. run setblock 13 -6 21 stone
execute if score #h tk_t matches -5.. run setblock 13 -5 21 stone
execute if score #h tk_t matches -4.. run setblock 13 -4 21 stone
execute if score #h tk_t matches -3.. run setblock 13 -3 21 stone
execute if score #h tk_t matches -2.. run setblock 13 -2 21 stone
execute if score #h tk_t matches -1.. run setblock 13 -1 21 stone
execute if score #h tk_t matches 0.. run setblock 13 0 21 stone
execute if score #h tk_t matches 1.. run setblock 13 1 21 stone
execute if score #h tk_t matches 2.. run setblock 13 2 21 stone
execute if score #h tk_t matches 3.. run setblock 13 3 21 stone
execute if score #h tk_t matches 4.. run setblock 13 4 21 stone
execute if score #h tk_t matches 5.. run setblock 13 5 21 stone
execute if score #h tk_t matches 6.. run setblock 13 6 21 stone
execute if score #h tk_t matches 7.. run setblock 13 7 21 stone
execute if score #h tk_t matches 8.. run setblock 13 8 21 stone
execute if score #h tk_t matches 9.. run setblock 13 9 21 stone
execute if score #h tk_t matches 10.. run setblock 13 10 21 stone
execute if score #h tk_t matches 11.. run setblock 13 11 21 stone
execute if score #h tk_t matches 12.. run setblock 13 12 21 stone
execute if score #h tk_t matches 13.. run setblock 13 13 21 stone
execute if score #h tk_t matches 14.. run setblock 13 14 21 stone
execute if score #h tk_t matches 15.. run setblock 13 15 21 stone
execute if score #h tk_t matches -10 run setblock 13 -10 21 grass_block
execute if score #h tk_t matches -9 run setblock 13 -9 21 grass_block
execute if score #h tk_t matches -8 run setblock 13 -8 21 grass_block
execute if score #h tk_t matches -7 run setblock 13 -7 21 grass_block
execute if score #h tk_t matches -6 run setblock 13 -6 21 grass_block
execute if score #h tk_t matches -5 run setblock 13 -5 21 grass_block
execute if score #h tk_t matches -4 run setblock 13 -4 21 grass_block
execute if score #h tk_t matches -3 run setblock 13 -3 21 grass_block
execute if score #h tk_t matches -2 run setblock 13 -2 21 grass_block
execute if score #h tk_t matches -1 run setblock 13 -1 21 grass_block
execute if score #h tk_t matches 0 run setblock 13 0 21 grass_block
execute if score #h tk_t matches 1 run setblock 13 1 21 grass_block
execute if score #h tk_t matches 2 run setblock 13 2 21 grass_block
execute if score #h tk_t matches 3 run setblock 13 3 21 grass_block
execute if score #h tk_t matches 4 run setblock 13 4 21 grass_block
execute if score #h tk_t matches 5 run setblock 13 5 21 grass_block
execute if score #h tk_t matches 6 run setblock 13 6 21 grass_block
execute if score #h tk_t matches 7 run setblock 13 7 21 grass_block
execute if score #h tk_t matches 8 run setblock 13 8 21 grass_block
execute if score #h tk_t matches 9 run setblock 13 9 21 grass_block
execute if score #h tk_t matches 10 run setblock 13 10 21 grass_block
execute if score #h tk_t matches 11 run setblock 13 11 21 grass_block
execute if score #h tk_t matches 12 run setblock 13 12 21 grass_block
execute if score #h tk_t matches 13 run setblock 13 13 21 grass_block
execute if score #h tk_t matches 14 run setblock 13 14 21 grass_block
execute if score #h tk_t matches 15 run setblock 13 15 21 grass_block
execute if score #h tk_t matches ..-10 run setblock 13 -9 21 water
execute if score #h tk_t matches ..-9 run setblock 13 -8 21 water
execute if score #h tk_t matches ..-8 run setblock 13 -7 21 water
execute if score #h tk_t matches ..-7 run setblock 13 -6 21 water
execute if score #h tk_t matches ..-6 run setblock 13 -5 21 water
execute if score #h tk_t matches ..-5 run setblock 13 -4 21 water
execute if score #h tk_t matches ..-4 run setblock 13 -3 21 water
execute if score #h tk_t matches ..-3 run setblock 13 -2 21 water
execute if score #h tk_t matches ..-2 run setblock 13 -1 21 water
execute if score #h tk_t matches ..-1 run setblock 13 0 21 water
execute if score #h tk_t matches ..0 run setblock 13 1 21 water
execute if score #h tk_t matches ..1 run setblock 13 2 21 water
execute if score #h tk_t matches ..2 run setblock 13 3 21 water
execute if score #h tk_t matches ..3 run setblock 13 4 21 water
execute if score #h tk_t matches ..4 run setblock 13 5 21 water
execute if score #h tk_t matches ..5 run setblock 13 6 21 water
execute if score #h tk_t matches ..6 run setblock 13 7 21 water
execute if score #h tk_t matches ..7 run setblock 13 8 21 water
