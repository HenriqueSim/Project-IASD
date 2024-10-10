from solution import * 

def test_load():
    # Test the load method for various input files
    bap = BAProblem()
    bap.load(open("Public2/ey104.dat"))
    #print(f"Solving ey101.dat")
    bap.solve()
    #print(f"Cost: {bap.cost([(10,0),(11,2),(3,4),(0,0)])}")
    
test_load()