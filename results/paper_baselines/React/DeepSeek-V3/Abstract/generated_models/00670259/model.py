import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Define parameters
        width = 50
        height = 30
        length = 200
        wall_thickness = 3
        edge_radius = 2
    
        # Create pipe with one closed end
        pipe = (
            cq.Workplane("XY")
            .box(width, height, length)  # Outer dimensions
            .faces(">Z")  # Select just the far end face
            .shell(-wall_thickness)  # Shell inward from selected face
            .edges("|Z").fillet(edge_radius)  # Add fillets to vertical edges
        )
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
