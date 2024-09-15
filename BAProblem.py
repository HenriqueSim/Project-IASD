import search

class BAProblem (search.Problem):
    
    def init(self):
        """Method that instantiate your class.
        You can change the content of this.
        self.initial is where the initial state of
        the BAP should be saved . """
        self.initial = None
        self.vessels = []
        self.berth = None
        
    def load(self,fh):
        """loads a BAP problem from the file object fh.
        You may initialize self.initialhere."""
    pass

    def cost(self, sol):
        """Compute cost of solution sol."""
    pass

    def check(self, sol) :
        """ Check if solution sol satisfies problem constraints. """
    pass