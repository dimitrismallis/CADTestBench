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
        # Define dimensions
        rect_length = 0.051687
        rect_width = 0.120604
        extrude_height = 0.75
    
        # For the trapezoid, I'll assume some reasonable dimensions since they're not fully specified
        trap_base = rect_length  # Same as rectangle's shorter edge
        trap_top = trap_base * 0.6  # Make top 60% of base
        trap_height = rect_width * 0.5  # Make height half of rectangle's width
    
        # Create a sketch with both shapes connected
        sketch = (
            cq.Sketch()
            # Draw the rectangle starting at origin
            .segment((0, 0), (rect_length, 0))
            .segment((rect_length, 0), (rect_length, rect_width))
            .segment((rect_length, rect_width), (0, rect_width))
            .segment((0, rect_width), (0, 0))
            # Draw the trapezoid attached to the left edge (shorter edge) of rectangle
            # Trapezoid vertices: bottom-left of rectangle is (0,0)
            # Bottom-right of trapezoid base is (trap_base, 0)
            # Top-left of trapezoid is (trap_base/2 - trap_top/2, trap_height)
            # Top-right of trapezoid is (trap_base/2 + trap_top/2, trap_height)
            .segment((0, 0), (0, -trap_height))  # Left side of trapezoid
            .segment((0, -trap_height), (trap_top/2, -trap_height))  # Top of trapezoid
            .segment((trap_top/2, -trap_height), (trap_base, 0))  # Right side of trapezoid
            .segment((trap_base, 0), (0, 0))  # Close the trapezoid back to origin
            .assemble()
        )
    
        # Extrude the combined shape
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrude_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00670457/gpt_generated.stl')
