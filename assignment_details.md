Assignment 1: Classical Planning

In this exercise you will perform classical planning for a planning scenario of your choosing.  The deliverables are:

Part 1: Domain Selection & Description

You must choose a planning scenario that is:

NOT Blocks World(or trivial variants)
Has at least 3-4 distinct actions
Has a state space that's not trivially small (interesting to plan in)
Inspired by a real-world application
Examples:

Robot Kitchen Assistant: Making recipes (get ingredient, chop, cook, plate, etc.)
Logistics/Delivery: Moving packages between locations via trucks
Drone Delivery: Pick up, fly to location, deliver, recharge
Assembly Line Robot: Pick part, attach, weld, inspect, package
Include the following in your markdown file:

The real-world scenario being modeled
What entities/objects exist in the domain
What the robot/agent is trying to accomplish
Why planning is needed (why can't a simple reflex agent do it?)
 

Part 2: STRIPS Formalization

Students must formalize their domain in STRIPS:

Predicates/Fluents- Define the vocabulary for describing states:

Examples for Kitchen domain:

- At(ingredient, location)

- Holding(ingredient)

- Chopped(ingredient)  

- Cooked(dish)

- Clean(surface)

- ArmEmpty

Action Schemas- Define at least 3 action templates with:

Name with parameters
Preconditions(what must be true)
Add effects(what becomes true)
Delete effects(what becomes false)
Example:

Action: Chop(ingredient)

Preconditions: {Holding(ingredient), At(Robot, CuttingBoard), Clean(CuttingBoard)}

Add: {Chopped(ingredient)}

Delete: {Clean(CuttingBoard)}

Example Problem Instance- Define:

A specific initial state(set of ground fluents)
A goal state(set of ground fluents that must be true)
Include all predicates, action schemas, and at least one example problem instance in your markdown file

 

Part 3: Python Implementation

Implement your domain and planner in Python and include all code files in the zip file submitted.

Domain definition
Define all ground actions for the problem instance (similar to BLOCKS_WORLD_ACTIONS in the lab)
Can be parameterized/generated programmatically for larger domains
Planner
is_applicable(state, action)
apply_action(state, action)
goal_satisfied(state, goal)
Eitherforward_search() (BFS) or heuristic_search() (A*)
Main
Define initial state and goal
Run the planner
Print the resulting plan (or "no plan found")
Print basic statistics (states explored, plan length)