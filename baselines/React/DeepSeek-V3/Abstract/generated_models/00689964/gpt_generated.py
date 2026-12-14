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
        hex_diameter = 10  # Distance between opposite sides of hexagon
        head_height = 5    # Height of hexagonal head
        shaft_diameter = 4 # Diameter of screw shaft at top
        shaft_length = 20  # Length of screw shaft
        taper_angle = 2    # Taper angle in degrees
    
        # Create hexagonal head with chamfer
        screw = (
            cq.Workplane("XY")
            .polygon(6, hex_diameter)  # 6-sided polygon with given diameter
            .extrude(head_height)      # Extrude to create head height
            .faces(">Z")               # Select top face
            .edges()                   # Select all edges of top face
            .chamfer(0.5)              # Add chamfer to top edges
        )
    
        # Add tapered screw shaft
        screw = (
            screw.faces("<Z")          # Select bottom face of head
            .workplane()               # Create new workplane
            .circle(shaft_diameter/2)  # Create shaft circle
            .extrude(-shaft_length, taper=taper_angle)  # Tapered extrude downward
        )
    
        return screw
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00689964/gpt_generated.stl')
