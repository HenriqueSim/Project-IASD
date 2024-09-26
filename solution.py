#import search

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

# Original class declaration BAProblem(search.Problem)
class BAProblem:
    
    def __init__(self):
        """Method that instantiate your class. You can change the content of this.
        self.initial is where the initial state of the BAP should be saved."""
        self.initial = None
        self.vessels = []
        self.berth = None
        
    def load(self,fh):
        """Method that loads a BAP problem from the file object fh.
        You may initialize self.initial here."""
        self.berth , self.vessels = parseProblem(fh)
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
    
    pass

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
        
    return berth, vessels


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