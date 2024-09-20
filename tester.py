from solution import BAProblem


def test_load():
    # Test the load method
    bap = BAProblem()
    bap.load(open("ex109.dat"))
    # test the example in the assignment example1.dat
    # assert bap.berth.size == 12
    # assert len(bap.vessels) == 4
    
    # assert bap.vessels[0].arrival == 10
    # assert bap.vessels[0].processing == 3
    # assert bap.vessels[0].size == 2
    # assert bap.vessels[0].weight == 1
    
    # assert bap.vessels[1].arrival == 11
    # assert bap.vessels[1].processing == 3
    # assert bap.vessels[1].size == 2
    # assert bap.vessels[1].weight == 1
    
    # assert bap.vessels[2].arrival == 3
    # assert bap.vessels[2].processing == 9
    # assert bap.vessels[2].size == 5
    # assert bap.vessels[2].weight == 1
    
    # assert bap.vessels[3].arrival == 0
    # assert bap.vessels[3].processing == 5
    # assert bap.vessels[3].size == 4
    # assert bap.vessels[3].weight == 1
    
    # print("load method is working fine")
    
    
    # Calculate the cost of a given solution
    # sol_1 = [(10, 0), (11, 2), (3, 4), (0, 0)]  # Example of a Valid sol
    # sol_2 = [(10, 0), (10, 1), (3, 4), (0, 0)]  # Example of an Invalid sol 
    # print("Solution cost:", bap.cost(sol_1))
    # print(bap.check(sol_1))
    # print("Solution cost:", bap.cost(sol_2))
    # print(bap.check(sol_2))

    sol109 = [(27, 0), (20, 0), (14, 0), (9, 0), (5, 0), (2, 0), (0, 0), (115, 1)]
    print("Solution cost:", bap.cost(sol109))
    print(bap.check(sol109))

test_load()