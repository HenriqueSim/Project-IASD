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
    
    #ACTIONS#
    
    def place_vessel(self, vessel_id, s_berth, vessel_list, new_time):
        # Remove outdated vessels from the list
        self.tl_berth = [vessel_info for vessel_info in self.tl_berth if vessel_info[1] > new_time - self.current_time]
        # update the times of the vessels that are still in the list
        if self.current_time != new_time:
            for i in range(len(self.tl_berth)):
                self.tl_berth[i] = (self.tl_berth[i][0], self.tl_berth[i][1] - (new_time - self.current_time), self.tl_berth[i][2])
        # Remove vessels that have finished processing
        self.tl_berth = [vessel_info for vessel_info in self.tl_berth if vessel_info[1] > 0]
        # Add the new vessel to the list
        self.tl_berth.append((vessel_id,vessel_list[vessel_id].processing, s_berth))
        self.current_time = new_time
        self.waiting_list.remove(vessel_id)
        
    #Handle#
    def advance_time(self):
        #Find the next time instant where a vessel will be processed or a vessel leaves the berth
        next_time = min([i[1] for i in self.tl_berth])
        self.current_time += next_time
        
        for i in range(len(self.tl_berth)):
            # Replace the tuple representing each vessel with a new one and update the "remaining time" value
            self.tl_berth[i] = (self.tl_berth[i][0], self.tl_berth[i][1] - next_time, self.tl_berth[i][2])

        self.tl_berth = [vessel_info for vessel_info in self.tl_berth if vessel_info[1] != 0]
        
    def __lt__(self, other):
        """
        Compare two states based on their flow time and current time.
        This allows UCS to prioritize states with lower path costs.
        """
        return self.flow_time < other.flow_time
                
                
   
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
        self.costbound = None
            
    def load(self,fh):
        """Method that loads a BAP problem from the file object fh.
        You may initialize self.initial here."""
        self.berth , self.vessels, self.last_vessel_to_arrive = parseProblem(fh)
        self.initial = State(0,[],[i for i in range(len(self.vessels))])    # Initialize the state with all vessels in the waiting list
        self.schedule = [0]*len(self.vessels) 
        self.costbound = calculate_greedy_overlap_bound(self.vessels, self.berth.size)
        print("Costbound: ", self.costbound)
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
            possible_placements,newtime = calculate_possible_placements(state, self.berth,self.vessels,i)
            j = possible_placements[0]
            #append all possible place actions at the current time or future
            if is_flow_time_short_enough(self.vessels[i], state, newtime, self.costbound):
                if self.vessels[i].arrival <= newtime:
                    actions.append(("place",i,j, newtime))
                else:
                    actions.append(("place",i,j, self.vessels[i].arrival))
        return actions

    def result(self, state, action):
        """Return the state that results from executing the given
        action in the given state. The action must be one of
        self.actions(state)."""
        new_state = copy.deepcopy(state)
        
        """call place_vessel method"""
        _, vessel_id, s_berth,next_timestamp = action
        new_state.place_vessel(vessel_id,s_berth, self.vessels, next_timestamp)
        last_arrival = 0
        #Recalculate next last arrival after placing and removing a vessel from waiting list
        for i in new_state.waiting_list:
            if last_arrival < self.vessels[i].arrival:
                last_arrival = self.vessels[i].arrival
                self.last_vessel_to_arrive = i
            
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
        # update the flow time of the state
        state2.flow_time = c + calculate_action_cost(action, state2, self.vessels)
        return state2.flow_time
        
    def solve(self):
        solution_node = uniform_cost_search(self)
        solution_path = solution_node.path()
        for node in solution_path:
            if node.action:
                if node.action[0] == "place":
                    # Save the starting time and berth section of each vessel in the schedule position corresponding to the vessel index
                    self.schedule[node.action[1]] = ((node.state.current_time, node.action[2]))
                    print(f"Action: {node.action}")
                    print(f"Resulting State: {node.state.tl_berth, node.state.waiting_list} , Time: {node.state.current_time}")

        print("Solution: ", self.schedule)
        print("Cost: ", self.cost(self.schedule))
        print("Valid: ", self.check(self.schedule))        
        
        return self.schedule

def calculate_fifo_bound(vessels):
    """
    Calculate the total weighted flow time for a FIFO sequence where vessels are processed 
    one after the other starting at berth position 0.

    Args:
        vessels: List of Vessel objects.

    Returns:
        Total weighted flow time (FIFO bound).
    """
    current_time = 0  # Start at time 0
    total_flow_time = 0  # Initialize total flow time
    
    # Sort vessels by arrival time (FIFO order)
    vessels_sorted = sorted(vessels, key=lambda vessel: vessel.arrival)
    
    for vessel in vessels_sorted:
        # The vessel must wait until it arrives, so update the current time if needed
        if current_time < vessel.arrival:
            current_time = vessel.arrival

        # Calculate when the vessel departs (ci = ui + pi)
        vessel_departure_time = current_time + vessel.processing

        # Flow time fi = departure time - arrival time
        flow_time = vessel_departure_time - vessel.arrival

        # Add the weighted flow time to the total cost
        total_flow_time += vessel.weight * flow_time

        # Update the current time to the vessel's departure time
        current_time = vessel_departure_time

    return total_flow_time

def calculate_greedy_overlap_bound(vessels, berth_size):
    """
    Calculate the total weighted flow time for a greedy overlapping approach where vessels 
    are processed one after the other, trying to overlap as much as possible while ensuring
    that no vessels overlap in berth position and time.

    Args:
        vessels: List of Vessel objects.
        berth_size: Total number of berth sections available.

    Returns:
        Total weighted flow time (greedy overlap bound).
    """
    current_time = 0  # Start at time 0
    total_flow_time = 0  # Initialize total flow time
    berth_occupancy = [0] * berth_size  # Track berth occupancy by section (end time for each section)

    # Sort vessels by arrival time (FIFO order)
    vessels_sorted = sorted(vessels, key=lambda vessel: vessel.arrival)
    
    for vessel in vessels_sorted:
        # Find the first time when enough contiguous berth sections are available
        earliest_start_time = max(vessel.arrival, current_time)
        berth_start = None
        
        while berth_start is None:
            for start_section in range(berth_size - vessel.size + 1):
                # Check if all sections are available at the earliest start time
                if all(berth_occupancy[s] <= earliest_start_time for s in range(start_section, start_section + vessel.size)):
                    berth_start = start_section
                    break
            if berth_start is None:
                # No berth available at current time, advance the time to the next free berth section
                earliest_start_time += 1

        # Calculate vessel departure time and update berth occupancy
        vessel_departure_time = earliest_start_time + vessel.processing
        for s in range(berth_start, berth_start + vessel.size):
            berth_occupancy[s] = vessel_departure_time
        
        # Calculate flow time and weighted flow time
        flow_time = vessel_departure_time - vessel.arrival
        total_flow_time += vessel.weight * flow_time
        
        # Update current time to ensure FIFO ordering
        current_time = earliest_start_time

    return total_flow_time

def is_flow_time_short_enough(vessel, state, newtime, costbound):
    """
    Calculate the flow time for placing a certain vessel.
    
    Args:
        vessel: The Vessel object to be placed.
        state: The current state of the problem.
        newtime: The current time or the time at which the vessel could be placed.
        costbound: The upper bound on the allowed cost.
    
    Returns:
        valid: Boolean indicating whether placing the vessel is within the costbound.
    """
    processing_time = vessel.processing
    
    # Calculate the earliest time the vessel can start processing
    start_time = max(newtime, vessel.arrival)
    
    # Calculate the departure time
    departure_time = start_time + processing_time
    
    # Calculate the flow time and weighted flow time
    flow_time = departure_time - vessel.arrival
    weighted_flow_time = flow_time * vessel.weight
    
    # Tentative total flow time for this action
    tentative_flow_time = state.flow_time + weighted_flow_time
    
    # Check if the tentative flow time exceeds the costbound
    if tentative_flow_time > costbound:
        return False  # Invalid action
    else:
        return True   # Valid action
      
def calculate_action_cost(action, state, vessels):
    # Find the vessel that was placed in the berth
    vessel_id = action[1]
    # Calculate the weighted flowtime of the vessel when he is placed in the berth
    flowtime = ((state.current_time + vessels[vessel_id].processing) - vessels[vessel_id].arrival) * vessels[vessel_id].weight
    return flowtime

def calculate_possible_placements(state, berth, vessels, i):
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
                if not (((i + v_size - 1) < state.tl_berth[j][2]) or (i > (state.tl_berth[j][2] + vessels[state.tl_berth[j][0]].size - 1))):
                    # If position i is invalid for vessel j, remove it from possible_s_berth
                    # At the end, we should only have values valid for every vessel
                    possible_s_berth.remove(i)
            
        return possible_s_berth
    
    possible_s_berth = check_state_vessel_pos(berth,vessels,i,state)
    newstate = copy.deepcopy(state)
    newtime = newstate.current_time
    if possible_s_berth == []:  # If there are no possible positions for the vessel, advance time to a logical timestamp and try again
        newstate.advance_time()
        return calculate_possible_placements(newstate, berth, vessels, i)    # Recursive call to try again with the updated state (time advanced)
    else:
        #delete newstate to avoid memory leak
        del newstate
        return possible_s_berth, newtime
           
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
    