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
        bar_length = 60
        bar_width = 10
        bar_height = 5
        circle1_diam = 15  # Larger circle
        circle2_diam = 12  # Smaller circle
        hole1_diam = 6
        hole2_diam = 5
    
        # Create the main rectangular bar
        result = cq.Workplane("XY").box(bar_length, bar_width, bar_height)
    
        # Add the larger cylinder at the left end
        large_cyl = cq.Workplane("XY").center(-bar_length/2, 0).circle(circle1_diam/2).extrude(bar_height)
        result = result.union(large_cyl)
    
        # Add the smaller cylinder at the right end
        small_cyl = cq.Workplane("XY").center(bar_length/2, 0).circle(circle2_diam/2).extrude(bar_height)
        result = result.union(small_cyl)
    
        # Now we need to drill holes in the cylindrical ends
        # We'll use a tagging approach to make sure we select the right faces
    
        # Tag the faces before adding cylinders
        result = cq.Workplane("XY").box(bar_length, bar_width, bar_height)
    
        # Add and tag the larger cylinder
        result = result.faces("<X").tag("left_face")
        large_cyl = cq.Workplane("XY").center(-bar_length/2, 0).circle(circle1_diam/2).extrude(bar_height)
        result = result.union(large_cyl)
    
        # Add and tag the smaller cylinder
        result = result.faces(">X").tag("right_face")
        small_cyl = cq.Workplane("XY").center(bar_length/2, 0).circle(circle2_diam/2).extrude(bar_height)
        result = result.union(small_cyl)
    
        # Actually, let's try a simpler approach - just select cylindrical faces by their properties
        # Drill hole in the larger end (need to recompute after union)
        result = cq.Workplane("XY").box(bar_length, bar_width, bar_height)
        large_cyl = cq.Workplane("XY").center(-bar_length/2, 0).circle(circle1_diam/2).extrude(bar_height)
        result = result.union(large_cyl)
        small_cyl = cq.Workplane("XY").center(bar_length/2, 0).circle(circle2_diam/2).extrude(bar_height)
        result = result.union(small_cyl)
    
        # Select the left face (larger cylinder) and drill hole
        # Use a more direct approach - select by position
        result = result.faces("<X").workplane().hole(hole1_diam)
    
        # Select the right face (smaller cylinder) and drill hole
        result = result.faces(">X").workplane().hole(hole2_diam)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00997229/gpt_generated.stl')
