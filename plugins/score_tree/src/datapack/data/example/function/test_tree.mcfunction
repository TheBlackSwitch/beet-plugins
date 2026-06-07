import math
from score_tree import BinaryTree

tree = BinaryTree("#animation", "temp")


TIME = 60 # The number of ticks for the animation

for i in range(TIME):
    coord_x = round(i / TIME * 10 - 5, 3)
    coord_y = round(math.sin(i / TIME * math.pi * 4) * 2, 3)

    # A cool particle trail

    tree.on(i + 7, f"particle electric_spark ^{coord_x} ^{coord_y} ^3") 
    tree.on(i + 7, f"particle minecraft:dust{{color:[1.0,0.0,1.0],scale:2}} ^{coord_x} ^{coord_y} ^3")

    tree.on(i + 7, f"particle electric_spark ^{coord_x} ^{1 - coord_y} ^3") 
    tree.on(i + 7, f"particle minecraft:dust{{color:[1.0,0.0,1.0],scale:2}} ^{coord_x} ^{1 - coord_y} ^3")

    tree.on(i + 7, f"particle electric_spark ^{-coord_x} ^{coord_y} ^3") 
    tree.on(i + 7, f"particle minecraft:dust{{color:[1.0,0.0,1.0],scale:2}} ^{-coord_x} ^{coord_y} ^3")

    tree.on(i + 7, f"particle electric_spark ^{-coord_x} ^{1 - coord_y} ^3") 
    tree.on(i + 7, f"particle minecraft:dust{{color:[1.0,0.0,1.0],scale:2}} ^{-coord_x} ^{1 - coord_y} ^3")

    coord_x, coord_y = (coord_y, coord_x)

    tree.on(i + 7, f"particle electric_spark ^{coord_x} ^{coord_y} ^3") 
    tree.on(i + 7, f"particle minecraft:dust{{color:[1.0,0.0,1.0],scale:2}} ^{coord_x} ^{coord_y} ^3")

    tree.on(i + 7, f"particle electric_spark ^{coord_x} ^{1 - coord_y} ^3") 
    tree.on(i + 7, f"particle minecraft:dust{{color:[1.0,0.0,1.0],scale:2}} ^{coord_x} ^{1 - coord_y} ^3")

    tree.on(i + 7, f"particle electric_spark ^{-coord_x} ^{coord_y} ^3") 
    tree.on(i + 7, f"particle minecraft:dust{{color:[1.0,0.0,1.0],scale:2}} ^{-coord_x} ^{coord_y} ^3")

    tree.on(i + 7, f"particle electric_spark ^{-coord_x} ^{1 - coord_y} ^3") 
    tree.on(i + 7, f"particle minecraft:dust{{color:[1.0,0.0,1.0],scale:2}} ^{-coord_x} ^{1 - coord_y} ^3")

tree.on((0, 10), "playsound minecraft:block.beacon.ambient master @a ~ ~ ~ 1.0 2.0")

    
execute at @a:
    tree.build()

scoreboard players add #animation temp 1
execute if score #animation temp matches ..99 run schedule function example:test_tree 1t







