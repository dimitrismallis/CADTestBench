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
        # Dimensions
        length = 0.0625   # short dimension
        width  = 0.75     # elongated dimension (shared edge)
        height = 0.0034   # thickness
    
        # Rectangle 1 (floor): lies flat in XY plane
        # Extends in +X direction, centered along Y
        # x: 0 to length, y: -width/2 to width/2, z: 0 to height
        floor_rect = (
            cq.Workplane("XY")
            .box(length, width, height, centered=(False, True, False))
        )
    
        # Rectangle 2 (wall): stands vertically in YZ plane
        # Extends in +Z direction, centered along Y
        # x: -height to 0, y: -width/2 to width/2, z: 0 to length
        # This way the wall's right face (x=0) aligns with the floor's left face (x=0)
        # and they share the elongated edge at x=0, z=0
        wall_rect = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(-height, 0, 0))
            .box(height, width, length, centered=(False, True, False))
        )
    
        # Combine both rectangles into a single compound
        result = floor_rect.union(wall_rect)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00002221/gpt_generated.stl')
