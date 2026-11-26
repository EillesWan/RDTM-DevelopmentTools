# 推进一列：按 #cursor 调用对应列函数，完成后游标 +1
execute if score #running tk_c matches 1 if score #cursor tk_c matches 0 run function tn_keep/col_000
execute if score #running tk_c matches 1 if score #cursor tk_c matches 1 run function tn_keep/col_001
execute if score #running tk_c matches 1 if score #cursor tk_c matches 2 run function tn_keep/col_002
execute if score #running tk_c matches 1 if score #cursor tk_c matches 3 run function tn_keep/col_003
execute if score #running tk_c matches 1 if score #cursor tk_c matches 4 run function tn_keep/col_004
execute if score #running tk_c matches 1 if score #cursor tk_c matches 5 run function tn_keep/col_005
execute if score #running tk_c matches 1 if score #cursor tk_c matches 6 run function tn_keep/col_006
execute if score #running tk_c matches 1 if score #cursor tk_c matches 7 run function tn_keep/col_007
execute if score #running tk_c matches 1 if score #cursor tk_c matches 8 run function tn_keep/col_008
execute if score #running tk_c matches 1 if score #cursor tk_c matches 9 run function tn_keep/col_009
execute if score #running tk_c matches 1 if score #cursor tk_c matches 10 run function tn_keep/col_010
execute if score #running tk_c matches 1 if score #cursor tk_c matches 11 run function tn_keep/col_011
execute if score #running tk_c matches 1 run scoreboard players add #cursor tk_c 1
execute if score #running tk_c matches 1 if score #cursor tk_c matches 12.. run scoreboard players set #running tk_c 0
