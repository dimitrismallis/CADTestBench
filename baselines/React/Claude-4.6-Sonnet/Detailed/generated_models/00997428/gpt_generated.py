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
        outer_diameter = 0.503822
        outer_radius = outer_diameter / 2
        cylinder_height = 0.75
    
        inner_diameter = 0.426316
        inner_radius = inner_diameter / 2
        hollow_depth = 0.710526
    
        rod_diameter = 0.05921
        rod_radius = rod_diameter / 2
        rod_length = 0.631579
    
        margin_from_top = 0.049342
        rod_height = cylinder_height - margin_from_top  # height from bottom where rod center is
    
        # Step 1: Create outer cylinder
        bucket = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(cylinder_height)
        )
    
        # Step 2: Create hollow space - sketch on top face, extrude downward (cut)
        bucket = (
            bucket
            .faces(">Z")
            .workplane()
            .circle(inner_radius)
            .cutBlind(hollow_depth)
        )
    
        # Step 3: Create the horizontal rod along X axis
        # Rod center is at (0, 0, rod_height), extends along X axis
        # Using XY plane rotated - easier to use a box-like approach or cylinder along X
    
        # Create rod as a cylinder along X axis
        # Workplane "YZ" has normal along X, so extrude goes in X direction
        # We need to center the rod, so extrude half in each direction
    
        rod_half = (
            cq.Workplane("YZ")
            .center(0, rod_height)
            .circle(rod_radius)
            .extrude(rod_length / 2)
        )
    
        # Create the other half by extruding in negative X direction
        rod_other_half = (
            cq.Workplane("YZ")
            .center(0, rod_height)
            .circle(rod_radius)
            .extrude(rod_length / 2, combine=False)
        )
    
        # Actually, let's use a simpler approach: create a full rod using translate
        # Create rod centered at origin along X axis, then translate to correct height
        rod = (
            cq.Workplane("YZ")
            .circle(rod_radius)
            .extrude(rod_length / 2)
        )
    
        # Mirror about YZ plane to get full rod
        rod_solid = rod.findSolid()
    
        # Use translate to position the rod
        # Create rod along X axis centered at (0,0,0), then move to rod_height
        rod_full = (
            cq.Workplane("YZ")
            .circle(rod_radius)
            .extrude(rod_length)
            .translate((-(rod_length/2), 0, rod_height))
        )
    
        # Combine bucket and rod
        result = bucket.union(rod_full)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997428/gpt_generated.stl')
