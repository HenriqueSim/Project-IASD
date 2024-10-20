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
    def __init__(self, current_time, tl_berth, waiting_list):
        self.current_time = current_time 
        self.tl_berth = tl_berth # Assumed to be a tuple list with the following logic [(vessel index, remaining time, initial berth),...]
        self.waiting_list = waiting_list # Assumed to be int list with vessel id's
        self.flow_time = 0 # Current weighted flow time at the current state
    
    def place_vessel(self, vessel_id, start_berth, vessel_list, new_time):
        """
        Action of placing a vessel on the berth
        
        Args:
            vessel_id: id of the vessel on the vessel_list 
            start_berth: starting berth position of the vessel
            vessel_list: list of vessels
            new_time: time instant of vessel placement 
        
        Effect:
            Changes the state
        """
        # Remove outdated vessels from the list
        self.tl_berth = [vessel_info for vessel_info in self.tl_berth if vessel_info[1] > new_time - self.current_time]
        
        # Update the times of the vessels that are still on the berth
        if self.current_time != new_time:
            for i in range(len(self.tl_berth)):
                self.tl_berth[i] = (self.tl_berth[i][0], self.tl_berth[i][1] - (new_time - self.current_time), self.tl_berth[i][2])
        
        # Remove vessels that have finished processing
        self.tl_berth = [vessel_info for vessel_info in self.tl_berth if vessel_info[1] > 0]
        
        # Add the new vessel to the berth
        self.tl_berth.append((vessel_id,vessel_list[vessel_id].processing, start_berth))
        
        # Update current time and remove the vessel from the waiting_list
        self.current_time = new_time
        self.waiting_list.remove(vessel_id)
        
    # Auxiliary handle
    def advance_time(self, next_arrival):
        """
        Advances time to either next vessel arrival or time of departure of the currently in processing vessel 
        
        Args:
            next_arrival: arrival time of vessel
        
        Effect:
            Changes the state
        """
        # Find the next time instant where a vessel will be processed or a vessel leaves the berth
        # vessel_info[1] represents the remaining processing time of a vessel
        if next_arrival > self.current_time:
            time_step = min(min([vessel_info[1] for vessel_info in self.tl_berth]), next_arrival - self.current_time)
        else:
            time_step = min([vessel_info[1] for vessel_info in self.tl_berth])
            
        self.current_time += time_step 
        
        # Update the "remaining time" value of all vessels
        for i in range(len(self.tl_berth)):
            self.tl_berth[i] = (self.tl_berth[i][0], self.tl_berth[i][1] - time_step, self.tl_berth[i][2])

        self.tl_berth = [vessel_info for vessel_info in self.tl_berth if vessel_info[1] != 0]
        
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
        self.nodes_created = 0
        
    def load(self,fh):
        self.berth , self.vessels, self.last_vessel_to_arrive = parseProblem(fh)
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
    
    def h(self,node):
        wl_fw = 0
        for i in node.state.waiting_list:
            wl_fw += self.vessels[i].processing*self.vessels[i].weight
        
        return wl_fw
    
    # def h(self,node):
    #     wl_fw = 0
        
    #     berth_array=[0]*self.berth.size
    #     for i in range(len(node.state.tl_berth)):
    #             sb = node.state.tl_berth[i][2]
    #             pi = node.state.tl_berth[i][1]
    #             vs = self.vessels[node.state.tl_berth[i][0]].size
    #             for j in range(sb,sb+vs):
    #                 berth_array[j]=pi
        

    #     def find_consecutive_space(berth_array):
    #         consecutive_space = 0
    #         aux = 0
    #         for k in range(len(berth_array)):
    #             if berth_array[k] == 0:
    #                 aux += 1
    #                 if aux > consecutive_space:
    #                     consecutive_space = aux
    #             else:
    #                 aux = 0
    #         return consecutive_space
        
        
    #     consecutive_space = find_consecutive_space(berth_array)
    #     b = 0
    #     for i in node.state.waiting_list:
    #         berth_array_c = copy.copy(berth_array)
    #         next_current_time = 0
    #         if node.state.current_time < self.vessels[i].arrival:
    #             next_current_time =  self.vessels[i].arrival
    #             berth_array_c=[(self.vessels[i].arrival - node.state.current_time) if y != 0 else y for y in berth_array_c]
    #             berth_array_c=[0 if z < 0 else z for z in berth_array_c]
    #         if (node.state.current_time >= self.vessels[i].arrival) or next_current_time != 0 :
    #             if self.vessels[i].size <= consecutive_space:
    #                 b = node.state.current_time - self.vessels[i].arrival
    #             else:
    #                 while (consecutive_space < self.vessels[i].size):
    #                     skip = None
    #                     #find minimum value different from 0
    #                     for j in range(len(berth_array_c)):
    #                         if berth_array_c[j] != 0:
    #                             if skip == None:
    #                                 skip = berth_array_c[j]                                
    #                             if skip > berth_array_c[j]:
    #                                 skip = berth_array_c[j]
    #                     berth_array_c=[0 if x == skip else x for x in berth_array_c]
    #                     consecutive_space = find_consecutive_space(berth_array_c)
    #                 if next_current_time != 0:
    #                     b = skip
    #                 else:
    #                     b = node.state.current_time + skip - self.vessels[i].arrival
                    
    #         wl_fw += (b + self.vessels[i].processing)*self.vessels[i].weight
    #     return wl_fw
    
        
    def actions(self, state):
        """Return the actions that can be executed in the given state."""
        
        actions = []
        
        # Check if there are vessels in waiting list that can be placed
        for i in state.waiting_list:
            possible_placements,new_time = calculate_possible_placements(state, self.berth,self.vessels,i)
            
            # Select the first possible action in order to have only one place action per vesssel that can be placed
            j = possible_placements[0]
            #for j in possible_placements:
            if self.vessels[i].arrival <= new_time:
                actions.append(("place",i,j, new_time))
            else:
                actions.append(("place",i,j, self.vessels[i].arrival))
        


                
            
        
        return actions

    def result(self, state, action):
        """Return the state that results from executing the given
        action in the given state. The action must be one of
        self.actions(state)."""
        
        if DEBUG_PRINT == True:
            berth_array=["*"]*self.berth.size
            for i in range(len(state.tl_berth)):
                    sb = state.tl_berth[i][2]
                    vi = state.tl_berth[i][0]
                    vs = self.vessels[state.tl_berth[i][0]].size
                    for j in range(sb,sb+vs):
                        berth_array[j]=vi
            print("State----------------------------")
            print(f"Fw:    {state.flow_time}")
            print(f"Berth: {berth_array}")
            print(f"WL:    {state.waiting_list}")
            print(f"Ct:    {state.current_time}")
            print("")
            print(f"Action: {action}")
            print("")
            
        
        new_state = copy.deepcopy(state)
        
        # Call place_vessel method
        _, vessel_id, s_berth,next_timestamp = action
        new_state.place_vessel(vessel_id,s_berth, self.vessels, next_timestamp)
        
        last_arrival = 0
        
        # Recalculate next last vessel to arrive after placing and removing a vessel from waiting list
        for i in new_state.waiting_list:
            if last_arrival < self.vessels[i].arrival:
                last_arrival = self.vessels[i].arrival
                self.last_vessel_to_arrive = i
        
        if DEBUG_PRINT == True:
            berth_array=["*"]*self.berth.size
            for i in range(len(new_state.tl_berth)):
                    sb = new_state.tl_berth[i][2]
                    vi = new_state.tl_berth[i][0]
                    vs = self.vessels[new_state.tl_berth[i][0]].size
                    for j in range(sb,sb+vs):
                        berth_array[j]=vi
            print("New State----")
            print(f"Berth: {berth_array}")
            print(f"WL:    {new_state.waiting_list}")
            print(f"Ct:    {new_state.current_time}")
            print("----------------------------------")
            print("")
        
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
        state2.flow_time = c + calculate_action_cost(action, state2, self.vessels)
        
        return state2.flow_time
        
    def solve(self):
        """Return solution in schedule form."""
        
        # Search algorithm used: Uniform Cost Search
        solution_node = astar_search(self, self.h)
        #solution_node = uniform_cost_search(self)
        solution_path = solution_node.path()
        
        # Represent solution in schedule form
        for node in solution_path:
            if node.action:
                if node.action[0] == "place":
                    # Save the starting time and berth section of each vessel in the schedule position corresponding to the vessel index
                    self.schedule[node.action[1]] = ((node.state.current_time, node.action[2]))
                print(f"Action: {node.action}")
                print(f"Resulting State: {node.state.tl_berth, node.state.waiting_list} , Time: {node.state.current_time}")
                print(f"Solution found with a path cost of {solution_node.path_cost}")
        print("Solution = ", self.schedule)
        print("Nodes created = ", self.nodes_created)
        return self.schedule
      
        
def calculate_action_cost(action, state, vessels):
    """ Calculate weighted flow time."""
    
    # Find the vessel that was placed in the berth
    vessel_id = action[1]
    
    # Calculate the weighted flowtime of the vessel when it is placed on the berth
    flowtime = ((state.current_time + vessels[vessel_id].processing) - vessels[vessel_id].arrival) * vessels[vessel_id].weight
    
    return flowtime


def calculate_possible_placements(state, berth, vessels, i):
    """ Returns possible positions of vessel placements and the time ."""
    def check_state_vessel_pos(berth,vessels,vessel_id,state):
        """ Returns possible positions of vessel placements in relation to the current berth."""
        
        possible_s_berth = []
        v_size = vessels[vessel_id].size
        max_berth_pos = berth.size - v_size #  Vessel can't be placed after this position
        
        if state.tl_berth == []:
            # If berth is empty we can put the vessel in any starting
            # berth position that doesn't cause the vessel to exceed the limit
            for k in range(max_berth_pos+1):
                possible_s_berth.append(k)
            return possible_s_berth
        
        # Fill every possible position at the start
        possible_s_berth = list(range(max_berth_pos + 1))
        
        for j in range(len(state.tl_berth)):
            for i in possible_s_berth[:]:  # Iterate over a copy of possible_s_berth
                # Check if starting position i is valid in relation to vessel j
                if not (((i + v_size - 1) < state.tl_berth[j][2]) or (i > (state.tl_berth[j][2] + vessels[state.tl_berth[j][0]].size - 1))):
                    # If position i is invalid for vessel j, remove it from possible_s_berth
                    # At the end, we should only have values valid for every vessel
                    possible_s_berth.remove(i)
            
        return possible_s_berth
    
    possible_s_berth = []
    
    if vessels[i].arrival <= state.current_time or state.tl_berth == []:
        possible_s_berth = check_state_vessel_pos(berth,vessels,i,state)
        
    newstate = copy.deepcopy(state)
    newtime = newstate.current_time
    
    # If there are no possible positions for the vessel, advance time to a logical timestamp and try again
    if possible_s_berth == []:  
        newstate.advance_time(vessels[i].arrival)
        
        # Recursive call to try again with the updated state (time advanced)
        return calculate_possible_placements(newstate, berth, vessels, i)    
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