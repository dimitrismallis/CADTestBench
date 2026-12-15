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
        # Outer trapezoid dimensions
        # Bottom base width, top base width, height
        outer_bottom = 60.0
        outer_top = 40.0
        outer_height = 30.0
        extrude_depth = 10.0
    
        # Inner (hole) trapezoid dimensions - smaller than outer
        inner_bottom = 44.0
        inner_top = 28.0
        inner_height = 20.0
    
        # Define outer trapezoid vertices (centered at origin)
        # Bottom edge centered at y = -outer_height/2
        # Top edge centered at y = +outer_height/2
        outer_pts = [
            (-outer_bottom / 2, -outer_height / 2),
            ( outer_bottom / 2, -outer_height / 2),
            ( outer_top / 2,     outer_height / 2),
            (-outer_top / 2,     outer_height / 2),
        ]
    
        # Define inner trapezoid vertices (centered at origin)
        inner_pts = [
            (-inner_bottom / 2, -inner_height / 2),
            ( inner_bottom / 2, -inner_height / 2),
            ( inner_top / 2,     inner_height / 2),
            (-inner_top / 2,     inner_height / 2),
        ]
    
        # Create outer trapezoid sketch
        outer_sketch = (
            cq.Sketch()
            .polygon(outer_pts, mode="a")
        )
    
        # Create inner trapezoid sketch (to subtract)
        inner_sketch = (
            cq.Sketch()
            .polygon(inner_pts, mode="a")
        )
    
        # Build the solid: extrude outer, then cut inner
        result = (
            cq.Workplane("XY")
            .placeSketch(outer_sketch)
            .extrude(extrude_depth)
            .faces(">Z")
            .workplane()
            .placeSketch(inner_sketch)
            .cutBlind(-extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00985482/gpt_generated.stl')
