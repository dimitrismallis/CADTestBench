import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        side = 8.0          # square side length
        height = 15.0       # extrusion height (~almost twice the side)
        wall_thickness = 1.2  # shell wall thickness
        stud_radius = 2.4   # stud circle radius
        stud_height = height / 7.0  # stud height ~1/7th of extrusion height
    
        # Step 1: Extrude a square to almost twice its side length
        brick = (
            cq.Workplane("XY")
            .rect(side, side)
            .extrude(height)
        )
    
        # Step 2: Hollow out the brick from the bottom, keeping the top
        # Shell with open bottom face
        brick = (
            brick
            .faces("<Z")   # select bottom face
            .shell(-wall_thickness)  # hollow out with negative thickness (inward)
        )
    
        # Step 3: Add a circular stud on top
        brick = (
            brick
            .faces(">Z")
            .workplane()
            .circle(stud_radius)
            .extrude(stud_height)
        )
    
        return brick
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00520726/gpt_generated.stl')
