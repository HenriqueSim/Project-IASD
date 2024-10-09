from solution_new import * 

def test_load():
    # Test the load method
    bap = BAProblem()
    bap.load(open("example_ez.dat"))
    bap.solve()
    print(f"Cost: {bap.cost([(6,0),(4,0)])}")
    
test_load()