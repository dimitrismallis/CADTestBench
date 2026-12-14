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
        # Bucket parameters
        outer_diameter = 0.503822
        outer_radius = outer_diameter/2
        height = 0.75
        inner_diameter = 0.426316
        inner_radius = inner_diameter/2
        hollow_depth = 0.710526
    
        # Create the main bucket cylinder
        bucket = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(height)
        )
    
        # Create the hollow interior
        bucket = (
            bucket.faces(">Z")
            .workplane()
            .circle(inner_radius)
            .cutBlind(-hollow_depth)
        )
    
        # Handle rod parameters
        rod_diameter = 0.05921
        rod_radius = rod_diameter/2
        rod_extension = 0.05  # Additional length to ensure penetration
        rod_length = outer_diameter + 2*rod_extension  # Extend beyond both sides
        top_margin = 0.049342
    
        # Position rod vertically (height - margin - rod radius)
        rod_z_pos = height - top_margin - rod_radius
    
        # Create rod centered in XZ plane, extending in Y
        rod = (
            cq.Workplane("XZ")
            .workplane(offset=-rod_length/2)
            .circle(rod_radius)
            .extrude(rod_length)
            .translate((0, 0, rod_z_pos))
        )
    
        # Combine bucket and rod
        final_result = bucket.union(rod)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00997428/gpt_generated.stl')
