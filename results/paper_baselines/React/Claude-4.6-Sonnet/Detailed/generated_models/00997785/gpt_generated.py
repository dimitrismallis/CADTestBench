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
        hex_side = 1.50001
        hex_height = 0.409382
        sq_side = 0.867904
        sq_height = 0.272921
    
        # Step 1: Create the hexagonal base
        # A regular hexagon with given side length
        hex_base = (
            cq.Workplane("XY")
            .polygon(6, hex_side * 2)  # polygon takes diameter (circumradius * 2)
            .extrude(hex_height)
        )
    
        # Step 2: Create the square on top, rotated 45 degrees
        # The square sits on top of the hexagon
        square_top = (
            cq.Workplane("XY")
            .workplane(offset=hex_height)
            .transformed(rotate=cq.Vector(0, 0, 45))
            .rect(sq_side, sq_side)
            .extrude(sq_height)
        )
    
        # Combine both parts
        result = hex_base.union(square_top)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997785/gpt_generated.stl')
