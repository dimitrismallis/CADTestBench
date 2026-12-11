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
        # Create the base cuboid
        base = cq.Workplane("XY").box(1.5, 1.5, 0.09375, centered=False)
    
        # Create a workplane on the bottom face for cutting
        # Bottom face is at Z = 0 (since box is not centered in Z)
        cut_wp = base.faces("<Z").workplane()
    
        # Draw the triangle to cut out
        # Triangle has right angle at bottom-right corner (1.5, 0)
        # One leg along bottom edge from (0.375, 0) to (1.5, 0) [length 1.125]
        # Other leg along right edge from (1.5, 0) to (1.5, 1.3125) [length 1.3125]
        triangle_cut = (
            cut_wp
            .moveTo(1.5, 0)  # Start at bottom-right corner
            .lineTo(1.5 - 1.125, 0)  # Move left along bottom edge to (0.375, 0)
            .lineTo(1.5, 1.3125)  # Move up to (1.5, 1.3125)
            .close()  # Close the triangle back to start point
            .cutThruAll()
        )
    
        return triangle_cut
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00673788/gpt_generated.stl')
