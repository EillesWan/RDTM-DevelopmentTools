# 每刻驱动：检查运行状态、显示进度并推进生成
execute if score #running tk_c matches 1 run titleraw @a actionbar {"rawtext":[{"text":"柏林噪声地形生成中 "},{"score":{"name":"#cursor","objective":"tk_c"}},{"text":" / "},{"score":{"name":"#total","objective":"tk_c"}}]}
execute if score #running tk_c matches 1 run function tn_keep/step
execute if score #running tk_c matches 1 run function tn_keep/step
execute if score #running tk_c matches 0 if score #notified tk_c matches 0 if score #cursor tk_c matches 12 run titleraw @a actionbar {"rawtext":[{"text":"柏林噪声地形生成完毕"}]}
execute if score #running tk_c matches 0 if score #notified tk_c matches 0 if score #cursor tk_c matches 12 run scoreboard players set #notified tk_c 1
