# 初始化：创建计分板并写入常量（可重复执行）
scoreboard objectives add tn_params dummy "RDM Noise Params"
scoreboard objectives add tn_tmp dummy "RDM Noise Temp"
scoreboard objectives add tn_ctrl dummy "RDM Noise Ctrl"
scoreboard players set #running tn_ctrl 0
scoreboard players set #cursor tn_ctrl 0
scoreboard players set #total tn_ctrl 30
scoreboard players set #notified tn_ctrl 1
# —— 运算常量 ——
scoreboard players set #k1024 tn_tmp 1024
scoreboard players set #k100 tn_tmp 100
scoreboard players set #k256 tn_tmp 256
scoreboard players set #k8 tn_tmp 8
scoreboard players set #k73 tn_tmp 73
scoreboard players set #k151 tn_tmp 151
scoreboard players set #k37 tn_tmp 37
scoreboard players set #k512 tn_tmp 512
scoreboard players set #k2 tn_tmp 2
scoreboard players set #k3 tn_tmp 3
scoreboard players set #gx0 tn_tmp 1
scoreboard players set #gy0 tn_tmp 0
scoreboard players set #gx1 tn_tmp -1
scoreboard players set #gy1 tn_tmp 0
scoreboard players set #gx2 tn_tmp 0
scoreboard players set #gy2 tn_tmp 1
scoreboard players set #gx3 tn_tmp 0
scoreboard players set #gy3 tn_tmp -1
scoreboard players set #gx4 tn_tmp 1
scoreboard players set #gy4 tn_tmp 1
scoreboard players set #gx5 tn_tmp -1
scoreboard players set #gy5 tn_tmp 1
scoreboard players set #gx6 tn_tmp 1
scoreboard players set #gy6 tn_tmp -1
scoreboard players set #gx7 tn_tmp -1
scoreboard players set #gy7 tn_tmp -1
