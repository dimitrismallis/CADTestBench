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
        # Parameters
        outer_radius = 30  # Increased for better visibility
        inner_radius = 25  # Increased difference between radii
        thickness = 10     # Increased thickness
        angle = 60         # Sector angle in degrees
        fillet_radius = 2  # For edge smoothing
    
        # Convert angle to radians for calculations
        angle_rad = math.radians(angle)
    
        # Calculate points for outer sector
        outer_p1 = (0, 0)
        outer_p2 = (outer_radius * math.cos(angle_rad), outer_radius * math.sin(angle_rad))
        outer_p3 = (outer_radius, 0)
    
        # Create outer sector with fillets
        outer = (
            cq.Workplane("XY")
            .moveTo(*outer_p1)
            .lineTo(*outer_p2)
            .threePointArc((outer_radius * math.cos(angle_rad/2), outer_radius * math.sin(angle_rad/2)), outer_p3)
            .close()
            .extrude(thickness)
            .edges("|Z").fillet(fillet_radius)  # Fillet vertical edges
            .edges(">Z").fillet(fillet_radius)  # Fillet top edges
            .edges("<Z").fillet(fillet_radius)  # Fillet bottom edges
        )
    
        # Calculate points for inner sector
        inner_p1 = (0, 0)
        inner_p2 = (inner_radius * math.cos(angle_rad), inner_radius * math.sin(angle_rad))
        inner_p3 = (inner_radius, 0)
    
        # Create inner cutout
        result = (
            outer.faces(">Z").workplane()
            .moveTo(*inner_p1)
            .lineTo(*inner_p2)
            .threePointArc((inner_radius * math.cos(angle_rad/2), inner_radius * math.sin(angle_rad/2)), inner_p3)
            .close()
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00684841/gpt_generated.stl')
