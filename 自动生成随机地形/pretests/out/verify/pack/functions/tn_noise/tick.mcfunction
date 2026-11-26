# 每刻驱动：检查运行状态、显示进度并推进生成
execute if score #running tn_ctrl matches 1 run titleraw @a actionbar {"rawtext":[{"text":"柏林噪声地形生成中 "},{"score":{"name":"#cursor","objective":"tn_ctrl"}},{"text":" / "},{"score":{"name":"#total","objective":"tn_ctrl"}}]}
execute if score #running tn_ctrl matches 1 run function tn_noise/step
execute if score #running tn_ctrl matches 1 run function tn_noise/step
execute if score #running tn_ctrl matches 1 run function tn_noise/step
execute if score #running tn_ctrl matches 0 if score #notified tn_ctrl matches 0 if score #cursor tn_ctrl matches 30 run titleraw @a actionbar {"rawtext":[{"text":"柏林噪声地形生成完毕"}]}
execute if score #running tn_ctrl matches 0 if score #notified tn_ctrl matches 0 if score #cursor tn_ctrl matches 30 run scoreboard players set #notified tn_ctrl 1
