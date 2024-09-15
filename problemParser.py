class problemParser:
    
    def __init__(self, fh):
        self.initial = None
        self.fh = fh
        
    def parseProblem(self, vessels, berth):
        # Read file line by line
        lines = self.fh.readlines()

        # Remove comment lines
        lines = [line.strip() for line in lines if not line.startswith('#')]

        # First line
        berth_size, num_vessels = map(int, lines[0].split())
        self.berth_size = berth_size

        # Vessels information
        for i in range(1, num_vessels + 1):
            vessel_data = lines[i].split()
            vessels[i - 1].arrival = int(vessel_data[0])
            
                    
        
    
    