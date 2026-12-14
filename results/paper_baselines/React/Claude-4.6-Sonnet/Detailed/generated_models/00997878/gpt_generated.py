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
        # Dimensions
        rect_length = 0.448905   # along Y axis (height of face)
        rect_width = 0.75        # along X axis (width of face)
        extrude_depth = 0.136861  # Z direction
    
        # Hole dimensions
        hole_length = 0.328467   # along Y axis
        hole_width = 0.229927    # along X axis
        gap_between_holes = 0.104015  # gap between the two holes along X
    
        # Hole corner radius (rounded corners) - use a reasonable fillet
        fillet_r = 0.02
    
        # Hole center positions along X
        hole_cx = gap_between_holes / 2 + hole_width / 2  # = 0.052008 + 0.114964 = 0.166971
    
        # Create the main rectangle sketch
        # Use Sketch API to create the profile with holes
        s = (
            cq.Sketch()
            .rect(rect_width, rect_length)
            # Left hole (negative X)
            .push([(-hole_cx, 0)])
            .rect(hole_width, hole_length, mode="s")
            # Right hole (positive X)
            .push([(hole_cx, 0)])
            .rect(hole_width, hole_length, mode="s")
        )
    
        result = (
            cq.Workplane("XY")
            .placeSketch(s)
            .extrude(extrude_depth)
        )
    
        # Add fillets to the hole edges (vertical edges of holes)
        # Select edges parallel to Z axis that are inside the holes
        result = result.edges("|Z").fillet(fillet_r)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997878/gpt_generated.stl')
