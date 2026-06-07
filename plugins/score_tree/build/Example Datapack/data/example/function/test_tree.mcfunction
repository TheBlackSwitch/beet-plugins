execute at @a run function example:test_tree/nested_tree_1
scoreboard players add #animation temp 1
execute if score #animation temp matches ..99 run schedule function example:test_tree 1
