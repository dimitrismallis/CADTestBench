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
        base_length = 1.5
        base_width = 0.75
        base_thickness = 0.034954
    
        col_length = 0.35911
        col_width = 0.581568
        col_height = 0.699153
    
        margin = 0.055864
    
        # Create the base (centered at origin)
        base = cq.Workplane("XY").rect(base_length, base_width).extrude(base_thickness)
    
        # Calculate Y position for columns (centered on Y, so just 0)
        col_y = 0
    
        # X positions for columns (symmetrical at each end, offset by margin)
        x_offset = (base_length / 2) - (col_length / 2) - margin
    
        # Place columns at both ends
        columns = (
            cq.Workplane("XY")
            .center(-x_offset, col_y)
            .rect(col_length, col_width)
            .extrude(col_height)
            .center(2 * x_offset, 0)
            .rect(col_length, col_width)
            .extrude(col_height)
        )
    
        # Combine base and columns
        assembly = base.union(columns)
    
        # Translate so the bottom of the columns aligns with the bottom of the base
        # The base is at Z=0..base_thickness, columns are at Z=0..col_height
        # So shift down by (col_height - base_thickness)
        z_shift = -(col_height - base_thickness)
        assembly = assembly.translate((0, 0, z_shift))
    
        return assembly
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997677/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997677/gpt_generated.step')
