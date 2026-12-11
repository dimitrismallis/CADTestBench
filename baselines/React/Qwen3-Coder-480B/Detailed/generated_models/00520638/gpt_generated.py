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
        length = 1.10769
        width = 0.474725
        height = 0.18989
    
        cylinder_diameter = length / 2
        cylinder_radius = cylinder_diameter / 2
        cylinder_height = width
    
        connector_height = cylinder_height / 2
    
        inner_cylinder_diameter = 0.194358
        inner_cylinder_radius = inner_cylinder_diameter / 2
    
        # Create base box
        base = cq.Workplane("XY").box(length, width, height)
    
        # Add cylinder on top of base (partially protruding - sitting on top of base)
        # Positioned so bottom of cylinder is at z = height/2 (top of base)
        cylinder = cq.Workplane("XY").workplane(offset=height/2).circle(cylinder_radius).extrude(cylinder_height)
    
        # Add connector box on top of cylinder (centered)
        connector = cq.Workplane("XY").workplane(offset=height/2 + cylinder_height).box(cylinder_diameter, cylinder_diameter, connector_height)
    
        # Combine base, cylinder, and connector
        assembly = base.union(cylinder).union(connector)
    
        # Subtract inner cylinder (through cylinder and connector only)
        inner_cylinder = cq.Workplane("XY").workplane(offset=height/2).circle(inner_cylinder_radius).extrude(cylinder_height + connector_height)
    
        # Subtract inner box (through cylinder and connector only)
        inner_box = cq.Workplane("XY").workplane(offset=height/2).box(inner_cylinder_diameter, inner_cylinder_diameter, cylinder_height + connector_height)
    
        # Perform subtractions
        assembly = assembly.cut(inner_cylinder).cut(inner_box)
    
        # Create arm using polyline
        arm_points = [
            (0, 0.316484),
            (-0.056, 0.483119),
            (length/2, 0.613244),
            (length/2, 0.434708)
        ]
    
        # Create arm profile in XZ plane and extrude along Y (width direction)
        # Place the profile so it connects appropriately to the assembly
        arm = cq.Workplane("XZ").polyline(arm_points).close().extrude(width/2, both=True)
    
        # Position arm to connect with the assembly
        arm = arm.translate((0, 0, 0))  # Keep at origin for now
    
        # Combine everything
        final_result = assembly.union(arm)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00520638/gpt_generated.stl')
