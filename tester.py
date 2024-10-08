from solution import * 

def test_load():
    # Test the load method
    bap = BAProblem()
    bap.load(open("example1.dat"))
    solutionNode = breadth_first_tree_search(bap)
    print(solutionNode.path)

test_load()