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
        # Define parameters
        large_radius = 0.489821
        small_radius = 0.319623
        offset = 0.260308
        height = 0.006808
    
        # Create the base shape with two overlapping large circles
        # First large circle
        s1 = cq.Sketch().circle(large_radius).located(cq.Location((-offset/2, 0)))
        # Second large circle
        s2 = cq.Sketch().circle(large_radius).located(cq.Location((offset/2, 0)))
        # Union them together
        base_shape = s1.face(s2, mode="a")
    
        # Create the hole pattern with two small circles
        # First small circle
        h1 = cq.Sketch().circle(small_radius).located(cq.Location((-offset/2, 0)))
        # Second small circle
        h2 = cq.Sketch().circle(small_radius).located(cq.Location((offset/2, 0)))
        # Union the holes together
        hole_shape = h1.face(h2, mode="a")
    
        # Subtract holes from base shape
        final_profile = base_shape.face(hole_shape, mode="s")
    
        # Extrude the 2D shape to create the 3D object
        result = cq.Workplane("XY").placeSketch(final_profile).extrude(height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00996457/gpt_generated.stl')
