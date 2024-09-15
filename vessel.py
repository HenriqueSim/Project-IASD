class vessel:
    def __init__(self, arrival, processing, size, weight):
        self.arrival = arrival            # Ai
        self.processing = processing      # Pi
        self.size = size                  # Si
        self.weight = weight              # Wi
        self.startingTime = None          # Ui
        self.startingBerth = None         # Vi
        self.flowTime = None              # Fi
        self.departureTime = None         # Ci
    
    @property
    def startingTime(self):
        return self.startingTime
    @startingTime.setter
    def setStartingTime(self, time):
        self.startingTime = time
    
    @property
    def startingBerth(self):
        return self.startingBerth
    @startingBerth.setter
    def setStartingBerth(self, berth):
        self.startingBerth = berth
    
    @property
    def flowTime(self):
        return self.flowTime
    @flowTime.setter
    def setFlowTime(self, time):
        self.flowTime = time

    @property
    def departureTime(self):
        return self.departureTime
    @departureTime.setter
    def setDepartureTime(self, time):
        self.departureTime = time

    
