from solution import * 

def test_load():
    # Test the load method
    bap = BAProblem()
    bap.load(open("ex100.dat"))
    solution_node = breadth_first_tree_search(bap)
    if solution_node:
        # Get the path from the initial state to the solution
        solution_path = solution_node.path()
        
        # Iterate over the path and print actions and resulting states
        for node in solution_path:
            if node.action:  # Only print actions that were taken (ignore the first node with no action)
                print(f"Action: {node.action}")
            print(f"Resulting State: {node.state.tl_berth, node.state.waiting_list}")
    else:
        print("No solution found.")
test_load()