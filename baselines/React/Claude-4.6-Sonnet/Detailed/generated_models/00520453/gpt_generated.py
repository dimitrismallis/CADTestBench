import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        base = 0.95149
        height = 0.15482
        extrude_depth = 0.11183
    
        # Define isosceles triangle vertices:
        # Base centered on X-axis, apex pointing in +Y direction
        half_base = base / 2
    
        # Vertices:
        # Bottom-left: (-half_base, 0)
        # Bottom-right: (half_base, 0)
        # Apex: (0, height)
    
        result = (
            cq.Workplane("XY")
            .moveTo(-half_base, 0)
            .lineTo(half_base, 0)
            .lineTo(0, height)
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00520453/gpt_generated.stl')
