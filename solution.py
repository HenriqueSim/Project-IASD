from search import *
import copy

DEBUG_PRINT = False
class Berth:
    def __init__(self, size):
        self.size = size
        self.occupance = [0]*size
       
        
class Vessel:
    def __init__(self, arrival, processing, size, weight):
        self.arrival = arrival             # Ai
        self.processing = processing       # Pi
        self.size = size                   # Si
        self.weight = weight               # Wi
        self._startingTime = None          # Ui
        self._startingBerth = None         # Vi
        self._flowTime = None              # Fi
        self._departureTime = None         # Ci
    
    @property
    def startingTime(self):
        return self._startingTime
    
    @startingTime.setter
    def setStartingTime(self, time):
        self._startingTime = time
    
    @property
    def startingBerth(self):
        return self._startingBerth
    
    @startingBerth.setter
    def setStartingBerth(self, berth):
        self._startingBerth = berth
    
    @property
    def flowTime(self):
        return self._flowTime
    
    @flowTime.setter
    def setFlowTime(self, time):
        self._flowTime = time

    @property
    def departureTime(self):
        return self._departureTime
    
    @departureTime.setter
    def setDepartureTime(self, time):
        self._departureTime = time


class State: 
    def __init__(self, waiting_list):
        self.waiting_list = waiting_list# List of vessels that have not been placed on the berth (for easier adaptation of the previous state representation)
        self.solution =  [(-1,-1)] * len(waiting_list) # Assumed to be a solution in the format of schedule [(entering time, initial berth),...]
        self.flow_time = 0 # Current weighted flow time at the current state
    
    def place_vessel(self, vessel_id, starting_time, starting_berth):
        """
        Action of placing a vessel on the berth
        
        Args:
            vessel_id: id of the vessel on the vessel_list 
            starting_time: time instant of vessel placement
            starting_berth: starting berth position of the vessel 
        
        Effect:
            Changes the state's solution
        """
        self.solution[vessel_id] = (starting_time, starting_berth)
        
    #Handler
    def remove_from_waiting_list(self, vessel_id):
        """
        Remove vessel from waiting list
        
        Args:
            vessel_id: id of the vessel to be removed
            
        Effect:
            Changes the state's waiting list
        """
        self.waiting_list.remove(vessel_id)
        
    def __lt__(self, other):
        """
        States are compared based on flow time
        """
        return self.flow_time < other.flow_time
    
                 
# Original class declaration BAProblem(search.Problem)
class BAProblem(Problem):
    
    def __init__(self):
        self.initial = None                   # Initial state
        self.vessels = []                     # Vessel list of problem       
        self.berth = None                     # Berth information of problem
        self.last_vessel_to_arrive = None                    
        self.schedule = []                    # Solution of problem in schedule form
        self.alfa = 1.0                       # Alpha value for weighted flow time
        self.beta = 1.0                       # Beta value for processing time
        self.gama = 1.0                       # Gama value for berth size
        self.nodes_created = 0                # Number of nodes created during search
            
    def load(self,fh):
        self.berth , self.vessels, self.last_vessel_to_arrive = parseProblem(fh)
        self.initial = State([i for i in range(len(self.vessels))])    # Initialize the state with all vessels in the waiting list
        self.schedule = [0]*len(self.vessels) 
        self.alpha, self.beta, self.gama = calculate_alpha_beta(self.vessels)
        return

    def cost(self, sol):
        """Computes the total cost (weighted flow time) of solution 'sol'."""
        return calculate_cost(self.vessels, sol)

    def check(self, sol) :
        """ Check if solution sol satisfies problem constraints. """
        answer = verify_vessel_arrival(self.vessels, self.berth, sol)
        if answer is False:
            return answer
        answer = verify_vessel_processing(self.vessels, sol)
        return answer
    
    def actions(self, state):
        """Return the actions that can be executed in the given state."""
        
        actions = []
        
        # Check if there are vessels in waiting list that can be placed
        for i in state.waiting_list:
            starting_time,starting_berth = calculate_possible_placements(state, self.berth, self.vessels,i, self)           
            actions.append(("place",i,starting_time,starting_berth))
        
        if DEBUG_PRINT == True:
            #berth_array=["*"]*self.berth.size
            # for i in range(len(state.solution)):
            #         sb = state.solution[i][2]
            #         vi = state.solution[i][0]
            #         vs = self.vessels[state.solution[i][0]].size
            #         for j in range(sb,sb+vs):
            #             berth_array[j]=vi
            print("State----------------------------")
            print(f"Solution: {state.solution}")
            print(f"Fw:    {state.flow_time}")
            #print(f"Berth: {berth_array}")
            print(f"WL:    {state.waiting_list}")
            print(f"Actions: {actions}")
            print("")

        return actions

    def result(self, state, action):
        """Return the state that results from executing the given
        action in the given state. The action must be one of
        self.actions(state)."""
        
        new_state = copy.deepcopy(state)
        
        # Call place_vessel method
        _, vessel_id, starting_time, starting_berth = action
        new_state.place_vessel(vessel_id,starting_time, starting_berth)
        new_state.remove_from_waiting_list(vessel_id)
        self.nodes_created += 1
            
        return new_state
    
    def goal_test(self, state):
        """Return True if the state is a goal."""
        
        # It is suficient that waiting_list is empty for state to be a goal state because if there 
        # are vessels still in processing while the waiting_list is empty no new flow time will be added
        if state.waiting_list == []:
            return True
        else:
            return False
    
    def path_cost(self, c, state1, action, state2):
        """Return the cost of a solution path that arrives at state2 with current path cost c."""

        # Update flow time of state
        state2.flow_time = self.cost(state2.solution)
        return state2.flow_time
        
    def solve(self):
        """Return solution in schedule form."""
        
        # Search algorithm used: Uniform Cost Search
        solution_node = astar_search(self,self.h)
        solution_path = solution_node.path()
        
        # Represent solution in schedule form
        for node in solution_path:
            if node.action:
                # Save the starting time and berth section of each vessel in the schedule position corresponding to the vessel index
                self.schedule[node.action[1]] = ((node.action[2], node.action[3]))
                #print(f"Action: {node.action}")
                #print(f"Resulting State: {node.state.solution, node.state.waiting_list}")
        print(f"Solution found with a path cost of {solution_node.path_cost}")
        print("Solution = ", self.schedule)
        if self.check(self.schedule):
            print("The solution valid")
        print(f"Nodes created: {self.nodes_created}")
        return self.schedule
    
    def h(self,node):
        wl_fw = 0
        alpha = self.alpha
        beta = self.beta
        gama = self.gama
        for i in node.state.waiting_list:
            wl_fw += ((self.vessels[i].size/self.berth.size + 1)**gama) * (self.vessels[i].processing**beta)*(self.vessels[i].weight**alpha)
        
        return wl_fw

def calculate_alpha_beta(vessels):
    weights = []
    processing_times = []
    # Extract weights and processing times from the vessels
    for vessel in vessels:
        weights.append(vessel.weight)
        processing_times.append(vessel.processing)
    
    # Calculate alpha and beta dynamically
    mean_weight = np.mean(weights)
    std_weight = np.std(weights)
    alpha = 1 + (np.log(1 + (std_weight / mean_weight)))**0.95  # CoV for weights
    
    beta = 1 + ((max(processing_times) - min(processing_times)) / max(processing_times))**30
    gama = 1.0
    print(f"Alpha: {alpha}")
    print(f"Beta: {beta}")
    print(f"Gama: {gama}")
    return alpha, beta, gama
      
def calculate_possible_placements(state, berth, vessels, i, baproblem):
    """
    Calculate the possible placements of a vessel on the berth
    
    Args:
        state: Current state
        berth: Berth information
        vessels: List of vessels
        i: Vessel id
        baproblem: Problem instance
        
    Returns:
        Returns the solution of the best possible placement of the vessel
        """
        
    test_state = copy.deepcopy(state)
    starting_time = vessels[i].arrival
    while (True):
        for j in range(berth.size - vessels[i].size + 1):
            test_state.place_vessel(i, starting_time, j)
            if baproblem.check(test_state.solution):    # Check if the placement is valid
                best_placement = test_state.solution[i]
                return best_placement
        starting_time += 1

def parseProblem(fh):
    """
    Parse the BA problem from the file object fh
    
    Args:
        fh: File object
    
    Returns:
        Returns a tuple with the berth and the list of vessels
    """
    
    # Read file line by line
    lines = fh.readlines()

    # Remove comment lines
    lines = [line.strip() for line in lines if not line.startswith('#')]

    # First line
    berth_size, num_vessels = map(int, lines[0].split())
    berth = Berth(berth_size)
    
    #Time instant of last vessel arrival
    last_arrival = 0
    last_vessel_to_arrive = 0
    
    vessels = []
    # Vessels information
    for i in range(1, num_vessels + 1):
        vessel_data = lines[i].split()
        vessel = Vessel(
            int(vessel_data[0]),    # Arrival time
            int(vessel_data[1]),    # Processing
            int(vessel_data[2]),    # Size
            int(vessel_data[3]))    # Weight
        vessels.append(vessel)
        
        if last_arrival < vessel.arrival:
            last_arrival = vessel.arrival
            last_vessel_to_arrive = i - 1
        
    return berth, vessels, last_vessel_to_arrive


def calculate_cost(vessels, sol):
    """
    Calculate the cost for a solution

    Args:
        vessels: List of vessels
        sol: Given solution

    Returns:
        Returns the total cost of the solution
    """
    total_cost = 0

    # For each vessel in the solution
    for i, (starting_time, starting_berth) in enumerate(sol):
        if ((starting_time,starting_berth) != (-1,-1)):
            vessel = vessels[i]

            # The departure time (ci) is the starting time + processing time (ui + pi)
            departureTime = starting_time + vessels[i].processing
            
            # The flow time (fi) is the departure time - arrival time (ci - ai)
            flowTime = departureTime - vessels[i].arrival

            # Add the weighted flow time (wi * fi) to the total cost
            total_cost += vessel.weight * flowTime

    return total_cost


def verify_vessel_arrival(vessels, berth, sol):
    """
    Check if there are conflicts between the time the vessel arrives at the berth and the time it starts being processed
    This is done first as way to quickly invalidate a solution (schedule) that would never be valid

    Args:
        vessels: List of vessels
        berth: Berth array

    Returns:
        Returns True if there are no conflicts (valid solution up until this point), False otherwise (invalid solution)
    """
    for i, (starting_time, starting_berth) in enumerate(sol):
        if (starting_time, starting_berth) != (-1,-1):
            if (starting_time < vessels[i].arrival) or verify_vessel_bad_placement(vessels[i],berth, (starting_time, starting_berth)):
                answer = False
                return answer
    answer = True
    return answer


def verify_vessel_processing(vessels, sol):
    """
    Check if schedule given has conflicts during vessel processing i.e. having vessels occupying the same space at the same time on the berth
    This is done by comparing the starting and exit time of each vessel to all the remaining vessels to identify if their time intervals intersect (does not repeat vessel pairs)
    If two vessels exist on the berth at the same time interval, check if the space they would occupy intersects

    Args:
        vessels: List of vessels

    Returns:
        Return True if vessels don't intersect (valid solution up until this point), False if they do (invalid solution)
    """
    answer = True
    for i, (starting_time, starting_berth) in enumerate(sol):
        if (starting_time, starting_time) != (-1,-1):
            departure_time_i = starting_time + vessels[i].processing
            for j in range(i+1,len(vessels)):
                starting_berth_j = sol[j][1]
                starting_time_j = sol[j][0]
                if (starting_time_j, starting_time_j) != (-1,-1):
                    departure_time_j = starting_time_j + vessels[j].processing
                    #Time check
                    if (starting_time >= departure_time_j) or (departure_time_i <= starting_time_j):
                        answer = True
                    #Space check
                    elif ((starting_berth + vessels[i].size - 1) < starting_berth_j) or (starting_berth > (starting_berth_j + vessels[j].size - 1)): 
                        answer = True
                    else:
                        answer = False
                        return answer
    return answer


def verify_vessel_bad_placement(vessel, berth, sol_tuple):
    """
    Check if vessel fits on the berth

    Args:
        vessels: List of vessels
        berth: Berth array

    Returns:
        Return True if vessels doesn't fit and False if it does
    """
    if sol_tuple[1] + vessel.size > berth.size:
        return True
    else:
        return False