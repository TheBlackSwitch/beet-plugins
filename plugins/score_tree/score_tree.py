
# ==========================================================================================================================================
# ------------------------------------------------------------------------------------------------------------------------------------------
#                                                            IMPORTS AND GLOBALS                                                                       
# ------------------------------------------------------------------------------------------------------------------------------------------
# ==========================================================================================================================================

from beet import Context, Function
from typing import Callable, TypeGuard
from mecha import Mecha
from mecha.contrib.nested_location import NestedLocationResolver
from bolt import Runtime
import math

__all__ = [
    "beet_default"
]

# ==========================================================================================================================================
# ------------------------------------------------------------------------------------------------------------------------------------------
#                                                                  MAIN PIPELINE                                                             
# ------------------------------------------------------------------------------------------------------------------------------------------
# ==========================================================================================================================================

def beet_default(ctx: Context):
    ctx.inject(BinTreeInject)


# ==========================================================================================================================================
# ------------------------------------------------------------------------------------------------------------------------------------------
#                                                            INJECTION FACTORY                                                                       
# ------------------------------------------------------------------------------------------------------------------------------------------
# ==========================================================================================================================================
# This class is used to inject code 

class BinTreeInject:
    INSTANCE: "BinTreeInject"

    runtime: Runtime
    mc: Mecha
    ctx: Context

    def __init__(self, ctx: Context):
        self.runtime = ctx.inject(Runtime)
        self.mc = ctx.inject(Mecha)

        # Resolve the location
        self.nested_location_resolver = ctx.inject(NestedLocationResolver)

        BinTreeInject.INSTANCE = self
        self.ctx = ctx
    
    def inject_commands(self, commands: str | list[str]):
        """Write a command to the original file"""
        if isinstance(commands, list):
            for command in commands:
                self.runtime.commands.append(self.mc.parse(command, using="command"))
        else:
            self.runtime.commands.append(self.mc.parse(commands, using="command"))

    def gen_nested_function(self, tree_generator: TreeGenerator) -> NestedFunction:
        tree_generator.nested_instance += 1
        return NestedFunction(tree_generator.namespace, f"{tree_generator.path}/nested_tree_{tree_generator.nested_instance}", self.ctx)

    def get_location(self) -> tuple[str, str]:
        return self.nested_location_resolver.resolve()

# ==========================================================================================================================================
# ------------------------------------------------------------------------------------------------------------------------------------------
#                                                             NESTED FUNCTION                                                                       
# ------------------------------------------------------------------------------------------------------------------------------------------
# ==========================================================================================================================================

class NestedFunction:  
    ctx: Context
    namespace: str
    path: str

    def __init__(self, namespace: str, path: str, ctx: Context):
        self.namespace = namespace
        self.path = path
        self.ctx = ctx

    def append(self, commands: list[str]):
        if(f"{self.namespace}:{self.path}" not in self.ctx.data.functions):
            self.ctx.data.functions[f"{self.namespace}:{self.path}"] = Function()
        
        for command in commands:
            self.ctx.data.functions[f"{self.namespace}:{self.path}"].append(command)
    
    def get_resource_location(self) -> str:
        return f'{self.namespace}:{self.path}'

    
# ==========================================================================================================================================
# ------------------------------------------------------------------------------------------------------------------------------------------
#                                                              Interval Class                                                                       
# ------------------------------------------------------------------------------------------------------------------------------------------
# ==========================================================================================================================================
# A utility class for defining an interval

class Interval:
    lo: int
    hi: int

    # Create an interval that spans the full integer range (of a scoreboard)
    @staticmethod
    def MAX() -> Interval:
        return Interval(-2147483648, 2147483647)
    
    # Generate an interval that is completely empty
    @staticmethod
    def EMPTY() -> Interval:
        return Interval(2147483647, -2147483648)
    
    # Create a new interval from an int, a tuple or another Interval (copy)
    @staticmethod
    def of(value: int | tuple[int, int] | Interval) -> Interval:
        if isinstance(value, int):
            return Interval(value, value)
        elif isinstance(value, tuple):
            return Interval(value[0], value[1])
        else:
            return Interval(value.lo, value.hi)

    def __init__(self, lo: int, hi: int):
        self.lo, self.hi = (lo, hi)

    # Get the crosssection from 2 intervals
    def __and__(self, other: Interval) -> Interval:
        cross_sect_lo = max(self.lo, other.lo)
        cross_sect_hi = min(self.hi, other.hi)
        return Interval(cross_sect_lo, cross_sect_hi)
    
    # Get the union from 2 intervals
    def __or__(self, other: int | Interval | tuple) -> Interval:
        interv = Interval.of(other)
        union_lo = min(self.lo, interv.lo)
        union_hi = max(self.hi, interv.hi)
        return Interval(union_lo, union_hi)
    
    # Represent this interval as a score range
    def __str__(self) -> str:
        if len(self) > 1:
            return f"{self.lo}..{self.hi}"
        else:
            return f"{self.lo}"

    # Get the width of this interval (returns 0 if invalid)
    def __len__(self) -> int:
        return max(self.hi - self.lo + 1, 0)
    
    # Check if this interval is valid
    def __bool__(self) -> bool:
        return len(self) > 0
    
    # Check if two intervals are equal
    def __eq__(self, other) -> bool:
        if isinstance(other, Interval):
            return self.lo == other.lo and self.hi == other.hi
        else:
            return False
    
    # Check if this interval contains (a part of) another interval or a single integer
    def contains(self, value: int | Interval) -> bool:
        interv = Interval.of(value)
        return bool(interv & self)
    
    # A small helper class, useful to represent the return value when counting the conditions
    class CondtionCount:
        total: int
        ranged: int
        exact: int

        def __init__(self, ranged: int, exact: int) -> None:
            self.total, self.ranged, self.exact = (ranged + exact, ranged, exact)
        
        def __repr__(self) -> str:
            return str(self.total)

    # Count all conditions in this interval
    def count_conditions(self, conditions: list[Condition]):
        ranged = 0
        exact = 0

        for cond in conditions:
            if isinstance(cond.value, Interval):
                ranged += bool(self and cond.value)
            else:
                exact += self.contains(cond.value)

        return self.CondtionCount(ranged, exact)
    
    # Get the smallest possible interval inside this one that still contains all the same checks 
    def get_condition_bounds(self, conditions: list[Condition]) -> Interval | None:
        bounds = None

        for cond in conditions:
            if cond.is_in_interval(self):
                bounds = bounds | (Interval.of(cond.value) & self) if bounds else Interval.of(cond.value) & self

        return bounds

    # Split the interval in half and get the lower half
    def get_lower_half(self):
        split = math.floor((self.lo + self.hi) / 2)
        return Interval(self.lo, split)
    
    # Split the interval in half and get the upper half
    def get_upper_half(self):
        split = math.floor((self.lo + self.hi) / 2)
        return Interval(split + 1, self.hi)

# ==========================================================================================================================================
# ------------------------------------------------------------------------------------------------------------------------------------------
#                                                              Condition CLASS                                                                       
# ------------------------------------------------------------------------------------------------------------------------------------------
# ==========================================================================================================================================
# A simple class to make the score check commands easier to read

class Condition:
    commands: list[str]
    value: int | Interval

    def __init__(self, value: int | Interval, command: str):
        self.value = value
        self.commands = [
            command
        ]

    def __repr__(self):
        return str(self.value)

    # Append a command to this condition
    def append_command(self, command: str):
        """Append a command to this check (this means the command has the same condition)"""
        self.commands.append(command)

    # Create a new condition
    @staticmethod
    def new(score: int | tuple[int, int], command: str, conditions: list[Condition]):
        
        val = Interval.of(score) if isinstance(score, tuple) else score

        # Append the command there if there is a condition with the same score check
        for cond in conditions:
            if cond.value == val:
                return cond.append_command(command)

        conditions.append(Condition(val, command))

    # Get the score check value from this condition
    def get_condition_str(self, score_holder: str, objective: str, interval = Interval.MAX()) -> str:

        # Range check
        if not interval.contains(self.value):
            return ""
        
        if isinstance(self.value, Interval):
            
            check_range = interval & self.value

            # Make sure the range is valid
            if len(check_range) > 1:
                return f"execute if score {score_holder} {objective} matches {check_range.lo}..{check_range.hi} run return run"
            else:
                return f"execute if score {score_holder} {objective} matches {check_range.lo} run return run"
    
        # Exact match
        else:
            return f"execute if score {score_holder} {objective} matches {self.value} run return run"
    

    def is_in_interval(self, interval: Interval) -> bool:
        return interval.contains(self.value)

# ==========================================================================================================================================
# ------------------------------------------------------------------------------------------------------------------------------------------
#                                                              MAIN CLASS                                                                 
# ------------------------------------------------------------------------------------------------------------------------------------------
# ==========================================================================================================================================
# The is the class the user will actually interact with

class BinaryTree:

    # The generator for this binary tree
    generator: TreeGenerator

# ------------------------------------------------------------------------------------------------------------------------------------------
# The part the user actually interacts with

    def __init__(self, score_holder: str, objective: str):
        namespace, path = BinTreeInject.INSTANCE.get_location()

        self.generator = TreeGenerator(objective, score_holder, BinTreeInject.INSTANCE, namespace, path) 


    def on(self, match: int | tuple[int, int], command: str):
        """Run a score check optimized using a binary tree"""
        self.generator.bounds = self.generator.bounds | match if self.generator.bounds else Interval.of(match)
        Condition.new(match, command, self.generator.conditions)

    def build(self):
        """Build this binary tree instance"""
        self.generator.generate()

# ==========================================================================================================================================
# ------------------------------------------------------------------------------------------------------------------------------------------
#                                                         Generator Class                                                                       
# ------------------------------------------------------------------------------------------------------------------------------------------
# ==========================================================================================================================================
# The class that actually generates the binary tree

class TreeGenerator:
    # Injector to access the beet pipeline / bolt context
    inject: BinTreeInject

    # Scoreboard stuff
    objective: str
    score_holder: str

    # Context of the file running it
    namespace: str
    path: str
    
    # A list of all conditions for this tree
    conditions: list[Condition] = []

    # The Interval covering all checks
    bounds = Interval.EMPTY()

    # The current number used for the function
    nested_instance = 0

    def __init__(self, objective: str, score_holder: str, inject: BinTreeInject, namespace: str, path: str):
        self.objective, self.score_holder, self.inject, self.namespace, self.path = (objective, score_holder, inject, namespace, path)
        self.conditions = []

    # Start the generation for this tree
    def generate(self):
        # Don't do anything when the tree hasn't been configured
        if len(self.conditions) <= 0:
            return

        func = self.inject.gen_nested_function(self)
        self.inject.inject_commands(f"function {func.get_resource_location()}")

        # We can't generate a tree with less than 3 but for 4 it's also not worth
        if len(self.conditions) < 4:
            for cond in self.conditions:
                func.append(self.single_condition(cond))
        else:
            func.append(self.split_range(self.bounds))

    # Generate a single condition (optionally it can be intersected with an interval)
    def single_condition(self, cond: Condition, interv = Interval.MAX()) -> list[str]:
        if len(interv) == 1:
            return cond.commands
        elif len(cond.commands) >= 2:
            func = self.inject.gen_nested_function(self)
            func.append(cond.commands)
            return [f'{cond.get_condition_str(self.score_holder, self.objective, interv)} function {func.path}']
        else:
            return [f'{cond.get_condition_str(self.score_holder, self.objective, interv)} {cond.commands[0]}']
        
    # Generate all conditions within an Interval
    def gen_conditions(self, interv: Interval) -> list[str]:
        commands = []

        for cond in self.conditions:
            if cond.is_in_interval(interv):
                commands.extend(self.single_condition(cond, interv))

        return commands

    # The main binary tree generation. This get's recursively called for each function
    def gen_binary_tree(self, interv: Interval) -> list[str]:
        commands = []

        if interv.count_conditions(self.conditions).total >= 3: # when there are 4 or more checks, it's valuable to split this interval in half
            return self.split_range(interv) 
        
        else:
            return self.gen_conditions(interv)
        
    # Split a range in half
    def split_range(self, interv: Interval) -> list[str]:
        commands = []

        if len(interv) == 1:
            return self.gen_conditions(interv)

        # Generate the lower half
        bounds = interv.get_lower_half().get_condition_bounds(self.conditions)
        if bounds: 
            if bounds.count_conditions(self.conditions).total > 1:
                func = self.inject.gen_nested_function(self)
                commands.append(f"execute if score {self.score_holder} {self.objective} matches {bounds} run return run function {func.get_resource_location()}")
                func.append(self.gen_binary_tree(bounds))

            else:
                commands.extend(self.gen_conditions(bounds))

        # Generate the upper half
        bounds = interv.get_upper_half().get_condition_bounds(self.conditions)
        if bounds:
            if bounds.count_conditions(self.conditions).total > 1:
                func = self.inject.gen_nested_function(self)
                commands.append(f"execute if score {self.score_holder} {self.objective} matches {bounds} run return run function {func.get_resource_location()}")
                func.append(self.gen_binary_tree(bounds))

            else:
                commands.extend(self.gen_conditions(bounds))

        return commands