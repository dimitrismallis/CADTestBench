import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Larger rectangle (door) in X-Y plane
        # Dimensions: 60 (X) x 40 (Y), extruded 5mm in Z
        door_length = 60.0
        door_width = 40.0
        door_extrude = 5.0
    
        # Smaller rectangle (hinge) in Y-Z plane
        # Approximately half the length and width: 30 (Z) x 20 (Y)
        # Extruded almost twice as much as door: ~9mm in X direction
        hinge_length = 30.0   # half of door_length
        hinge_width = 20.0    # half of door_width
        hinge_extrude = 9.0   # almost twice door_extrude (2 * 5 = 10, so ~9)
    
        # Create the door (larger rectangle) in XY plane, centered at origin
        # It spans X: -30 to 30, Y: -20 to 20, Z: 0 to 5
        door = (
            cq.Workplane("XY")
            .rect(door_length, door_width)
            .extrude(door_extrude)
        )
    
        # The door's right edge is at X = door_length/2 = 30
        # The hinge connects at this edge, in the Y-Z plane
        # Hinge is in Y-Z plane, so it's extruded in the X direction
        # Hinge centered at same Y center (0), Z centered at door mid-height (door_extrude/2)
        # Hinge spans Y: -10 to 10, Z: -15 to 15 (centered at origin)
        # But we want it connected at the door edge X=30
        # Hinge extrudes from X=30 outward (or inward)
    
        # Place hinge: centered in Y at 0, centered in Z at door_extrude/2
        # The hinge rectangle is in YZ plane at X = door_length/2
        # Extrude in +X direction by hinge_extrude
    
        hinge = (
            cq.Workplane("YZ")
            .center(0, door_extrude / 2)  # center Y at 0, Z at door mid-height
            .rect(hinge_width, hinge_length)
            .extrude(hinge_extrude)
        )
    
        # Combine door and hinge
        result = door.union(hinge)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00524912/gpt_generated.stl')
