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
        outer_radius = 50.0   # outer radius of the annulus
        inner_radius = 40.0   # inner radius of the annulus (wall thickness = 10mm)
        height = 60.0         # height of the extruded cylinder
    
        # Step 1: Create the annulus (ring) shape and extrude it
        # Draw outer circle, then subtract inner circle to get annulus
        annulus = (
            cq.Workplane("XY")
            .circle(outer_radius)       # outer circle
            .circle(inner_radius)       # inner circle (creates a hole)
            .extrude(height)            # extrude the annulus upward
        )
    
        # Step 2: Create a solid circular disk at the bottom to close the cylinder
        bottom_disk = (
            cq.Workplane("XY")
            .circle(outer_radius)       # solid circle with outer radius
            .extrude(2.0)               # thin disk (2mm thick) at the bottom
        )
    
        # Combine the annulus with the bottom disk
        result = annulus.union(bottom_disk)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00520675/gpt_generated.stl')
