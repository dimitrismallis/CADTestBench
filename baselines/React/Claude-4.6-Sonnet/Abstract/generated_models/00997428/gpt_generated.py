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
        outer_radius = 30
        outer_height = 50
        inner_radius = 27
        inner_depth = 46  # leaves 4mm bottom
    
        rod_radius = 3
        rod_length = outer_radius * 2 + 10  # slightly larger than diameter
        rod_height = outer_height - 5  # near the top of the cylinder
    
        # Step 1: Create the outer cylinder
        bucket = cq.Workplane("XY").circle(outer_radius).extrude(outer_height)
    
        # Step 2: Create the inner hole (doesn't go all the way through)
        # Extrude from the top face downward
        bucket = (
            bucket
            .faces(">Z")
            .workplane()
            .circle(inner_radius)
            .cutBlind(inner_depth)
        )
    
        # Step 3: Create the horizontal rod passing through both sides
        # The rod is oriented along the X axis, centered at (0, 0, rod_height)
        rod = (
            cq.Workplane("YZ")
            .workplane(origin=(0, 0, rod_height))
            .circle(rod_radius)
            .extrude(rod_length / 2)
        )
    
        # Create the other half of the rod (in the negative X direction)
        rod2 = (
            cq.Workplane("YZ")
            .workplane(origin=(0, 0, rod_height))
            .circle(rod_radius)
            .extrude(rod_length / 2, combine=False)
        )
    
        # Better approach: create rod centered at origin in XY plane, then position it
        # Rod along X axis, centered at (0, 0, rod_height)
        rod = (
            cq.Workplane(cq.Plane(origin=(0, 0, rod_height), xDir=(0, 1, 0), normal=(1, 0, 0)))
            .circle(rod_radius)
            .extrude(rod_length / 2)
        )
    
        rod_neg = (
            cq.Workplane(cq.Plane(origin=(0, 0, rod_height), xDir=(0, 1, 0), normal=(-1, 0, 0)))
            .circle(rod_radius)
            .extrude(rod_length / 2)
        )
    
        # Combine rod halves
        full_rod = rod.union(rod_neg)
    
        # Union the rod with the bucket
        result = bucket.union(full_rod)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00997428/gpt_generated.stl')
