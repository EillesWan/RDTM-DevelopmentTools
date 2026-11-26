# 初始化：创建计分板并写入常量（可重复执行）
scoreboard objectives add rdm_noise dummy "RDM Noise Params"
scoreboard objectives add rdm_tmp dummy "RDM Noise Temp"
scoreboard objectives add rdm_ctrl dummy "RDM Noise Ctrl"
scoreboard players set #running rdm_ctrl 0
scoreboard players set #cursor rdm_ctrl 0
scoreboard players set #total rdm_ctrl 30
scoreboard players set #notified rdm_ctrl 1
# —— 运算常量 ——
scoreboard players set #k1024 rdm_tmp 1024
scoreboard players set #k100 rdm_tmp 100
scoreboard players set #k256 rdm_tmp 256
scoreboard players set #k8 rdm_tmp 8
scoreboard players set #k73 rdm_tmp 73
scoreboard players set #k151 rdm_tmp 151
scoreboard players set #k37 rdm_tmp 37
scoreboard players set #k512 rdm_tmp 512
scoreboard players set #k2 rdm_tmp 2
scoreboard players set #k3 rdm_tmp 3
scoreboard players set #gx0 rdm_tmp 1
scoreboard players set #gy0 rdm_tmp 0
scoreboard players set #gx1 rdm_tmp -1
scoreboard players set #gy1 rdm_tmp 0
scoreboard players set #gx2 rdm_tmp 0
scoreboard players set #gy2 rdm_tmp 1
scoreboard players set #gx3 rdm_tmp 0
scoreboard players set #gy3 rdm_tmp -1
scoreboard players set #gx4 rdm_tmp 1
scoreboard players set #gy4 rdm_tmp 1
scoreboard players set #gx5 rdm_tmp -1
scoreboard players set #gy5 rdm_tmp 1
scoreboard players set #gx6 rdm_tmp 1
scoreboard players set #gy6 rdm_tmp -1
scoreboard players set #gx7 rdm_tmp -1
scoreboard players set #gy7 rdm_tmp -1
