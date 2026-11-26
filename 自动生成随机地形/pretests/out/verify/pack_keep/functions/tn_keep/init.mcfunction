# 初始化：创建计分板并写入常量（可重复执行）
scoreboard objectives add tk_p dummy "RDM Noise Params"
scoreboard objectives add tk_t dummy "RDM Noise Temp"
scoreboard objectives add tk_c dummy "RDM Noise Ctrl"
scoreboard players set #running tk_c 0
scoreboard players set #cursor tk_c 0
scoreboard players set #total tk_c 12
scoreboard players set #notified tk_c 1
# —— 运算常量 ——
scoreboard players set #k1024 tk_t 1024
scoreboard players set #k100 tk_t 100
scoreboard players set #k256 tk_t 256
scoreboard players set #k8 tk_t 8
scoreboard players set #k73 tk_t 73
scoreboard players set #k151 tk_t 151
scoreboard players set #k37 tk_t 37
scoreboard players set #k512 tk_t 512
scoreboard players set #k2 tk_t 2
scoreboard players set #k3 tk_t 3
scoreboard players set #gx0 tk_t 1
scoreboard players set #gy0 tk_t 0
scoreboard players set #gx1 tk_t -1
scoreboard players set #gy1 tk_t 0
scoreboard players set #gx2 tk_t 0
scoreboard players set #gy2 tk_t 1
scoreboard players set #gx3 tk_t 0
scoreboard players set #gy3 tk_t -1
scoreboard players set #gx4 tk_t 1
scoreboard players set #gy4 tk_t 1
scoreboard players set #gx5 tk_t -1
scoreboard players set #gy5 tk_t 1
scoreboard players set #gx6 tk_t 1
scoreboard players set #gy6 tk_t -1
scoreboard players set #gx7 tk_t -1
scoreboard players set #gy7 tk_t -1
