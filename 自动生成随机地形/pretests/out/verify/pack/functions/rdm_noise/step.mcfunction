# 推进一列：按 #cursor 调用对应列函数，完成后游标 +1
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 0 run function rdm_noise/col_000
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 1 run function rdm_noise/col_001
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 2 run function rdm_noise/col_002
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 3 run function rdm_noise/col_003
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 4 run function rdm_noise/col_004
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 5 run function rdm_noise/col_005
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 6 run function rdm_noise/col_006
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 7 run function rdm_noise/col_007
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 8 run function rdm_noise/col_008
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 9 run function rdm_noise/col_009
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 10 run function rdm_noise/col_010
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 11 run function rdm_noise/col_011
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 12 run function rdm_noise/col_012
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 13 run function rdm_noise/col_013
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 14 run function rdm_noise/col_014
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 15 run function rdm_noise/col_015
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 16 run function rdm_noise/col_016
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 17 run function rdm_noise/col_017
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 18 run function rdm_noise/col_018
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 19 run function rdm_noise/col_019
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 20 run function rdm_noise/col_020
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 21 run function rdm_noise/col_021
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 22 run function rdm_noise/col_022
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 23 run function rdm_noise/col_023
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 24 run function rdm_noise/col_024
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 25 run function rdm_noise/col_025
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 26 run function rdm_noise/col_026
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 27 run function rdm_noise/col_027
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 28 run function rdm_noise/col_028
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 29 run function rdm_noise/col_029
execute if score #running rdm_ctrl matches 1 run scoreboard players add #cursor rdm_ctrl 1
execute if score #running rdm_ctrl matches 1 if score #cursor rdm_ctrl matches 30.. run scoreboard players set #running rdm_ctrl 0
