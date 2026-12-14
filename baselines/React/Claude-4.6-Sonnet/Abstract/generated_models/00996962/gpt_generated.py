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
        plate_width = 40    # X direction
        plate_height = 60   # Z direction (height), width is 2/3 of height: 40 = 2/3 * 60
        plate_depth = 10    # Y direction (thickness/depth)
    
        slot_width = 6      # Width of the slot in X direction
        # Slot runs full height (bottom to top)
    
        # Step 1: Create the rectangular plate
        # Using XY plane, extruding in Z direction
        # Actually, let's think of it as: rectangle in XZ plane, depth in Y
        # Box centered at origin: width along X, height along Z, depth along Y
        plate = (
            cq.Workplane("XY")
            .box(plate_width, plate_depth, plate_height)
        )
    
        # Step 2: Select the front face (face at minimum Y, i.e., facing -Y)
        # On this face, sketch a small rectangle centered at X=0, running full height
        # The slot width is 6mm, height matches the plate height (full through)
        # We cut through in Y direction (depth of plate)
    
        result = (
            plate
            .faces("<Y")          # front face (minimum Y)
            .workplane()          # create workplane on this face
            .rect(slot_width, plate_height)  # small rectangle: 6mm wide, full height
            .cutThruAll()         # cut through the entire plate
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00996962/gpt_generated.stl')
