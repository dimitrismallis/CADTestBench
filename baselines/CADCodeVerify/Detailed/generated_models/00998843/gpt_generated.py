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
        base_length = 0.5
        base_width = 0.75
        base_height = 0.15
    
        upper_length = 0.5
        upper_width = 0.35
        upper_height = 0.15
    
        hole_diameter = 0.2
    
        # Create base block
        base = cq.Workplane("XY").box(base_length, base_width, base_height, centered=True)
    
        # Calculate Y offset for upper block (so it's flush with one end)
        y_offset = (base_width - upper_width) / 2
    
        # Create upper block on top of base, flush with +Y edge
        upper = (
            cq.Workplane("XY")
            .transformed(offset=(0, y_offset, base_height / 2))
            .box(upper_length, upper_width, upper_height, centered=True)
        )
    
        # Combine base and upper block
        model = base.union(upper)
    
        # Center of upper block (relative to model): X=0, Y=base_width/2 - upper_width/2, Z=base_height + upper_height/2
        hole_center_y = (base_width / 2) - (upper_width / 2)
        hole_center_z = base_height + (upper_height / 2)
    
        # Drill hole through both blocks, centered in upper block
        model = (
            model
            .faces(">Z")
            .workplane(centerOption="ProjectedOrigin")
            .center(0, hole_center_y)
            .hole(hole_diameter, depth=base_height + upper_height)
        )
    
        # Find the bounding box center and shift model to origin
        bb = model.val().BoundingBox()
        center_x = (bb.xmax + bb.xmin) / 2
        center_y = (bb.ymax + bb.ymin) / 2
        center_z = (bb.zmax + bb.zmin) / 2
    
        model = model.translate((-center_x, -center_y, -center_z))
    
        return model
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998843/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998843/gpt_generated.step')
