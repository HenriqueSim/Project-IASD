from solution import * 

def test_load():
    # Test the load method
    bap = BAProblem()
    bap.load(open("example2.dat"))
    print(bap.solve())
    print(f"Cost: {bap.cost([(0,0),(8,0),(5,0)])}")
    
test_load()