import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Isosceles triangle with base angles close to 90 degrees
        # Let's use base angles of 80 degrees (close to 90)
        # Base width = 20mm, so half-base = 10mm
        # Height = half_base * tan(base_angle)
    
        base_angle_deg = 80  # degrees, close to 90
        half_base = 10.0     # mm
        height = half_base * math.tan(math.radians(base_angle_deg))
    
        # Triangle vertices:
        # Bottom-left: (-half_base, 0)
        # Bottom-right: (half_base, 0)
        # Apex: (0, height)
    
        p1 = (-half_base, 0)
        p2 = (half_base, 0)
        p3 = (0, height)
    
        extrude_depth = 10.0  # mm
    
        result = (
            cq.Workplane("XY")
            .moveTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .lineTo(p3[0], p3[1])
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00670466/gpt_generated.stl')
