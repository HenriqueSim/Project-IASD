from search import *
import copy

class Berth:
    def __init__(self, size):
        self.size = size
        self.occupance = [0]*size
        
class Vessel:
    def __init__(self, arrival, processing, size, weight):
        self.arrival = arrival            # Ai
        self.processing = processing      # Pi
        self.size = size                  # Si
        self.weight = weight              # Wi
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
    def __init__(self, current_time, tl_berth, waiting_list):
        self.current_time = current_time 
        self.tl_berth = tl_berth #Assumed to be a tuple list with the following logic [(vessel index, remaining time, initial berth),...]
        self.waiting_list = waiting_list #Assumed to be int list with vessel id's
        self.flow_time = 0
    
    def __lt__(self, other):
        """
        Compare two states based on their flow time and current time.
        This allows UCS to prioritize states with lower path costs.
        """
        return self.flow_time < other.flow_time
    #ACTIONS#
    
    def place_vessel(self, vessel_id, s_berth, vessel_list):
        #not sure if this works
        self.tl_berth.append((vessel_id,vessel_list[vessel_id].processing, s_berth))
        self.waiting_list.remove(vessel_id)

    def advance_time(self, vessel_list, possible_actions):
        #In case the tuple list is empty, we can jump to when a new vessel in the waiting list can be placed
        if (self.tl_berth == []):
            if(self.current_time >= 0 and self.current_time <= 7):
                print("--------------------")
                print("No vessels on berth at time ", self.current_time)
                print("Next vessel arrival at ", calculate_current_time(self,vessel_list, possible_actions))
                print("Current waiting list: ", self.waiting_list)
                print("Current possible actions: ", possible_actions)
                print("--------------------")
            new_time = calculate_current_time(self,vessel_list, possible_actions)
            if (new_time >= self.current_time):
                #print("Advancing time to ", new_time)
                self.current_time = new_time
        else:
            #Update state current time
            self.current_time = self.current_time + 1 #assuming unit time step
            # Update the remaining time on each vessel in processing on the berth
            for i in range(len(self.tl_berth)):
                # Replace the tuple representing each vessel with a new one and update the "remaining time" value
                self.tl_berth[i] = (self.tl_berth[i][0], self.tl_berth[i][1] - 1, self.tl_berth[i][2])
            
            self.tl_berth = [vessel_info for vessel_info in self.tl_berth if vessel_info[1] != 0]
            
            for i in range(len(self.tl_berth)):
                vessel_id = self.tl_berth[i][0]
                if self.tl_berth[i][1] == vessel_list.[vessel_id].processing:
                    fw_step = ((self.current_time + vessel_list[vessel_id].processing - vessel_list[vessel_id].arrival)*vessel_list[vessel_id].weight)/vessel_list[vessel_id].processing
                    self.flow_time += fw_step
       
# Original class declaration BAProblem(search.Problem)
class BAProblem(Problem):
    
    def __init__(self):
        """Method that instantiate your class. You can change the content of this.
        self.initial is where the initial state of the BAP should be saved."""
        self.initial = None
        self.vessels = []
        self.berth = None
        self.last_vessel_to_arrive = None
        self.schedule = []
            
    def load(self,fh):
        """Method that loads a BAP problem from the file object fh.
        You may initialize self.initial here."""
        self.berth , self.vessels, self.last_vessel_to_arrive = parseProblem(fh)
        print("Last vessel to arrive: ", self.last_vessel_to_arrive)
        self.initial = State(0,[],[i for i in range(len(self.vessels))])    # Initialize the state with all vessels in the waiting list
        self.schedule = [0]*len(self.vessels) 
        
        return 

    def cost(self, sol):
        """Computes the total cost (weighted flow time) of solution 'sol'."""
        return calculate_cost(self.vessels, sol)

    def check(self, sol) :
        """ Check if solution sol satisfies problem constraints. """
        answer = verify_vessel_arrival(self.vessels, self.berth)
        if answer is False:
            return answer
        answer = verify_vessel_processing(self.vessels)
        return answer
    
    def actions(self, state):
        """Return the actions that can be executed in the given
        state. The result would typically be a list, but if there are
        many actions, consider yielding them one at a time in an
        iterator, rather than building them all at once."""
        
        actions = []
        #check if there are vessels in waiting list that can be placed
        for i in state.waiting_list:
            if state.current_time >= self.vessels[i].arrival:
                possible_s_berth = check_state_vessel_pos(self.berth,self.vessels,i,state)
                for j in possible_s_berth:
                    #append all possible place actions
                    actions.append(("place",i,j))
        # Check if the vessel has a "place" action in the possible_actions list
        has_last_vessel_place_action = any(action[0] == "place" and action[1] == self.last_vessel_to_arrive for action in actions)
        #print(f"Current time:  {state.current_time}, actions: {actions}, has_last_vessel_place_action: {has_last_vessel_place_action}")
        if  ((not has_last_vessel_place_action) and state.tl_berth == []) or (actions == [] and state.tl_berth != []):
            #advancing time is always a valid action except when we are at the last vessel
            actions.append(("advance",))
            print(f"I will advance and have this Berth:{state.tl_berth} WL: {state.waiting_list}")
        
        return actions

    def result(self, state, action):
        """Return the state that results from executing the given
        action in the given state. The action must be one of
        self.actions(state)."""
        new_state = copy.deepcopy(state)
        
        if action[0] == "place":
            """call place_vessel method"""
            _, vessel_id, s_berth = action
            new_state.place_vessel(vessel_id,s_berth, self.vessels)
            last_arrival = 0
            #Recalculate next last arrival after placing and removing a vessel from waiting list
            for i in new_state.waiting_list:
                if last_arrival < self.vessels[i].arrival:
                    last_arrival = self.vessels[i].arrival
                    self.last_vessel_to_arrive = i


                
        elif action[0] == "advance":
            """call advance_time method"""
            new_state.advance_time(self.vessels, self.actions(state))
            
        return new_state
    
    def goal_test(self, state):
        """Return True if the state is a goal. The default method compares the
        state to self.goal or checks for state in self.goal if it is a
        list, as specified in the constructor. Override this method if
        checking against a single self.goal is not enough."""
        
        # MAYBE REPLACE BY CUSTOM METHOD?
        if state.waiting_list == []:
            return True
        else:
            return False
    
    def path_cost(self, c, state1, action, state2):
        """Return the cost of a solution path that arrives at state2 from
        state1 via action, assuming cost c to get up to state1. If the problem
        is such that the path doesn't matter, this function will only look at
        state2. If the path does matter, it will consider c and maybe state1
        and action. The default method costs 1 for every step in the path."""
        return state2.flow_time
        
        
    
    def solve(self):
        solution_node = breadth_first_tree_search(self)
        solution_path = solution_node.path()
        for node in solution_path:
            if node.action:
                if node.action[0] == "place":
                    # Save the starting time and berth section of each vessel in the schedule position corresponding to the vessel index
                    self.schedule[node.action[1]] = ((node.state.current_time, node.action[2]))
                print(f"Action: {node.action}")
                print(f"Resulting State: {node.state.tl_berth, node.state.waiting_list} , Time: {node.state.current_time}")
                print(f"Solution found with a path cost of {solution_node.path_cost}")
        print("Solution = ", self.schedule)
        return self.schedule
                         
def calculate_action_cost(action, state, vessels):
    # Find the vessel that was placed in the berth
    vessel_id = action[1]
    # Calculate the weighted flowtime of the vessel when he is placed in the berth
    flowtime = ((state.current_time + vessels[vessel_id].processing) - vessels[vessel_id].arrival) * vessels[vessel_id].weight
    return flowtime

def calculate_current_time(state, vessel_list, possible_actions):
    next_arrival = 10000  # Arbitrary large value for initialization
    
    for i in state.waiting_list:
        # Check if the vessel has a "place" action in the possible_actions list
        has_place_action = any(action[0] == "place" and action[1] == i for action in possible_actions)
        
        if not has_place_action:  # If the vessel has no "place" action, consider its arrival time
            if vessel_list[i].arrival < next_arrival:
                next_arrival = vessel_list[i].arrival
                
    return next_arrival
                
def check_state_vessel_pos(berth,vessels,vessel_id,state):
    possible_s_berth = []
    v_size = vessels[vessel_id].size
    max_berth_pos = berth.size - v_size #vessel can't be placed after this position
    
    if state.tl_berth == []:
        #If berth is empty we can put the vessel in any starting
        #berth position that doesn't cause the vessel
        #to exceed the limit
        for k in range(max_berth_pos+1):
            possible_s_berth.append(k)
        return possible_s_berth
    
    #Fill every possible position at the start
    possible_s_berth = list(range(max_berth_pos + 1))
    
    for j in range(len(state.tl_berth)):
        for i in possible_s_berth[:]:  # Iterate over a copy of possible_s_berth
            # Check if starting position i is valid in relation to vessel j
            if not (((i + v_size - 1) < state.tl_berth[j][2]) or (i > (state.tl_berth[j][2] + vessels[j].size - 1))):
                # If position i is invalid for vessel j, remove it from possible_s_berth
                # At the end, we should only have values valid for every vessel
                possible_s_berth.remove(i)
        
    return possible_s_berth                     
           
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
        vessel = vessels[i]
        vessel.setStartingTime = starting_time  # Set the starting time (ui)
        vessel.setStartingBerth = starting_berth  # Set the starting berth section (vi)

        # The departure time (ci) is the starting time + processing time (ui + pi)
        vessel.setDepartureTime = vessel.startingTime + vessel.processing
        
        # The flow time (fi) is the departure time - arrival time (ci - ai)
        vessel.setFlowTime = vessel.departureTime - vessel.arrival

        # Add the weighted flow time (wi * fi) to the total cost
        total_cost += vessel.weight * vessel.flowTime

    return total_cost

def verify_vessel_arrival(vessels, berth):
    """
    Check if there are conflicts between the time the vessel arrives at the berth and the time it starts being processed
    This is done first as way to quickly invalidate a solution (schedule) that would never be valid

    Args:
        vessels: List of vessels
        berth: Berth array

    Returns:
        Returns True if there are no conflicts (valid solution up until this point), False otherwise (invalid solution)
    """
    for vessel in vessels:
        if (vessel.startingTime < vessel.arrival) or verify_vessel_bad_placement(vessel,berth):
            answer = False
            return answer
    answer = True
    return answer

def verify_vessel_processing(vessels):
    """
    Check if schedule given has conflicts during vessel processing i.e. having vessels occupying the same space at the same time on the berth
    This is done by comparing the starting and exit time of each vessel to all the remaining vessels to identify if their time intervals intersect (does not repeat vessel pairs)
    If two vessels exist on the berth at the same time interval, check if the space they would occupy intersects

    Args:
        vessels: List of vessels

    Returns:
        Return True if vessels don't intersect (valid solution up until this point), False if they do (invalid solution)
    """
    for i in range(len(vessels)):
        for j in range(i+1,len(vessels)):
            #Time check
            if (vessels[i].startingTime >= vessels[j].departureTime) or (vessels[i].departureTime <= vessels[j].startingTime):
                answer = True
            #Space check
            elif ((vessels[i].startingBerth+vessels[i].size-1)<vessels[j].startingBerth) or (vessels[i].startingBerth > (vessels[j].startingBerth+vessels[j].size -1)): 
                answer = True
            else:
                answer = False
                return answer
    return answer

def verify_vessel_bad_placement(vessel, berth):
    """
    Check if vessel fits on the berth

    Args:
        vessels: List of vessels
        berth: Berth array

    Returns:
        Return True if vessels doesn't fit and False if it does
    """
    if vessel.startingBerth+vessel.size > berth.size:
        return True
    else:
        return False
    