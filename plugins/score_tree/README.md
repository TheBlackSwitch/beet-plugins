# Score tree
This plugin is used to easily generate binary tree score checks with many optimizations. 

# :sparkles: features
- Allows exact matching
- Allows range matching
- Many optimizations to reduce the function and check count
- Entries with the same matching get bundeled together into a function

This plugin is currently focusing on optimizing the amount of score checks. This doesn't mean that it's optimizing on file count. It currently creates many files that aren't strictly neccesarly (especially with range checks) but by removing them you get no additional performance gain (maybe even a performance decrease)

> [!WARNING]
> This plugin requires bolt

# :computer: usage

**inside any bolt-processed file**:
```python
from score_tree import BinaryTree

tree = BinaryTree("example", "@s") # Supply the tree with a scoreboard objective and a score holder

tree.on(1, 'say Checked: 1') # run a command when said score is 1

tree.on((1, 50), 'scoreboard players remove @s example 1') # run a command when said score is between 1..50

say before the tree # this runs before the tree

tree.build() # The commands will be generated here

say after the tree # this runs after the tree
```
