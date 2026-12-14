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
        base_length = 100.0
        height = 220.0
        wall_thickness = 10.0
        extrude_height = 10.0
    
        # Create outer right-angled triangle using the fluent API
        # Right angle at origin, base along X axis, height along Y axis
        outer_profile = cq.Workplane("XY").moveTo(0, 0).lineTo(base_length, 0).lineTo(0, height).close()
    
        # Create the outer solid by extruding
        outer_solid = outer_profile.extrude(extrude_height)
    
        # Create inner profile by offsetting the outer profile inward
        # Note: offset2D with negative value moves inward for closed shapes
        try:
            inner_profile = cq.Workplane("XY").moveTo(0, 0).lineTo(base_length, 0).lineTo(0, height).close().offset2D(-wall_thickness)
            inner_solid = inner_profile.extrude(extrude_height)
    
            # Subtract inner solid from outer solid to create hollow shape
            final_result = outer_solid.cut(inner_solid)
        except:
            # If offset fails, fall back to manual inner triangle
            inner_profile = cq.Workplane("XY").moveTo(wall_thickness, wall_thickness).lineTo(base_length - wall_thickness*1.5, wall_thickness).lineTo(wall_thickness, height - wall_thickness*1.5).close()
            inner_solid = inner_profile.extrude(extrude_height)
            final_result = outer_solid.cut(inner_solid)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00980412/gpt_generated.stl')
