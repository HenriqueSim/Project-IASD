from solution import * 

def test_load():
    # Test the load method
    bap = BAProblem()
    bap.load(open("ex100.dat"))
    solutionNode = breadth_first_tree_search(bap)
    solutionNode.path if solutionNode else print("No solution found")

test_load()