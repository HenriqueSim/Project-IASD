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
        self.actions = [] # Heuristic value of the state
    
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
        self.nodes_created = 0                # Number of nodes created during search
            
    def load(self,fh):
        self.berth , self.vessels, self.last_vessel_to_arrive = parseProblem(fh)
        self.initial = State([i for i in range(len(self.vessels))])    # Initialize the state with all vessels in the waiting list
        self.schedule = [0]*len(self.vessels) 
        return

    def cost(self, sol):
        """Computes the total cost (weighted flow time) of solution 'sol'."""
        return calculate_cost(self.vessels, sol)

    def check(self, sol) :
        """ Check if solution sol satisfies problem constraints. """
        answer = verify_vessel_processing(self.vessels, self.berth, sol)
        return answer
    
    def actions(self, state):
        """Return the actions that can be executed in the given state."""
        return state.actions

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
        solution_node = astar_search(self, self.h)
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
    
    def h(self, node):
        """
        Heuristic function to estimate the cost of reaching the goal state from the current node.
        
        Args:
            node: The current node in the search tree.
            
        Returns:
            Estimated cost to reach the goal state.
        """
        actions = []
        estimated_flow_time = 0
        next_available_time = [0] * self.berth.size  # Track next available berth slot time
        
        # Check if there are vessels in waiting list that can be placed
        for i in node.state.waiting_list:
            starting_time, starting_berth = calculate_possible_placements(node.state, self.berth, self.vessels, i, self)
            
            # Calculate idle time (penalty for leaving berth idle)
            idle_time_penalty = max(0, next_available_time[starting_berth] - starting_time)
            
            actions.append(("place", i, starting_time, starting_berth))
            
            # Calculate mooring time, including processing time
            estimated_mooring_time = starting_time - self.vessels[i].arrival + self.vessels[i].processing
            
            # Add weighted flow time + idle time penalty
            estimated_flow_time += (estimated_mooring_time * self.vessels[i].weight) + 0.075*idle_time_penalty
            
            # Update next available time for the berth slot
            next_available_time[starting_berth] = starting_time + self.vessels[i].processing
        
        node.state.actions = actions
    
        return estimated_flow_time
    
    def special_check(self, sol, i, starting_time, starting_berth):
        """ Check if solution sol satisfies problem constraints. """
        answer = True
        departure_time_i = starting_time + self.vessels[i].processing
        for j in range(len(self.vessels)):
            starting_berth_j = sol[j][1]
            starting_time_j = sol[j][0]
            if (starting_time_j, starting_time_j) != (-1,-1) and (j != i):
                departure_time_j = starting_time_j + self.vessels[j].processing
                #Time check
                if (starting_time >= departure_time_j) or (departure_time_i <= starting_time_j):
                    answer = True
                #Space check
                elif ((starting_berth + self.vessels[i].size - 1) < starting_berth_j) or (starting_berth > (starting_berth_j + self.vessels[j].size - 1)): 
                    answer = True
                else:
                    answer = False
                    return answer
        return answer
    
      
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
        
    starting_time = vessels[i].arrival
    while (True):
        j = have_space(state.solution, i, starting_time, berth, vessels)
        if j != -1 and baproblem.special_check(state.solution, i, starting_time, j):    # Check if the placement is valid
                best_placement = (starting_time, j)
                return best_placement
        starting_time += advance_time(state.solution,i, starting_time, vessels)

def advance_time(solution, vessel_id, time, vessels):
    """
    Calculate the time to advance to the next possible placement of a vessel
    
    Args:
        sol: Solution
        i: Vessel id
        
    Returns:
        Returns the time to advance to the next possible placement
    """
    time_jump = 10000   # Initialize time_jump with an arbitrary big number
    for i, (starting_time, starting_berth) in enumerate(solution):
        if (starting_time, starting_berth) != (-1,-1) and i != vessel_id and starting_time + vessels[i].processing > time:    # The vessels[i] is still in the berth when we are trying to place the vessels[vessel_id]:
                time_jump = min(time_jump, starting_time + vessels[i].processing - time)
    return time_jump

def have_space(solution, vessel_id, time, berth, vessels):
    """
    Check if there is space in the berth for a vessel at a given time.
    
    Args:
        solution: The current solution containing placed vessels.
        vessel: The vessel to be placed (with attributes 'size' and 'processing').
        time: The time at which we want to place the vessel.
        berth: The berth object that defines the size of the berth and its schedule.
        
    Returns:
        Boolean: True if there is space in the berth at the given time, False otherwise.
    """
    vessel = vessels[vessel_id]
    berth_ocupance = [0]*berth.size
    #Loop for each vessel in solution
    for i, (starting_time, starting_berth) in enumerate(solution):
        if (starting_time, starting_berth) != (-1,-1) and i != vessel_id and (starting_time <= time < starting_time + vessels[i].processing or time <= starting_time < time + vessel.processing):  # The vessels[i] is still in the berth when we are trying to place the vessels[vessel_id]
            for j in range(starting_berth, starting_berth + vessels[i].size):
                berth_ocupance[j] = 1

    # calculate the biggest contiguous space available
    space = 0
    max_space_available = 0
    for j in range(berth.size):
        if berth_ocupance[j] == 0:
            space += 1
            if space > max_space_available:
                max_space_available = space
                if space == 1:  # Initial berth slot availabe
                    initial_slot = j
        else:
            space = 0   # Reset space
    

    if max_space_available >= vessel.size:
        return initial_slot
    return -1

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


def verify_vessel_processing(vessels,berth,sol):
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
            if (starting_time < vessels[i].arrival) or verify_vessel_bad_placement(vessels[i],berth, (starting_time, starting_berth)):
                answer = False
                return answer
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