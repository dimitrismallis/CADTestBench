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
        # All units in meters, convert to mm for CadQuery (1m = 1000mm)
        stem_length = 0.036 * 1000      # 36 mm (thickness, X)
        stem_width = 0.0135 * 1000      # 13.5 mm (width, Y)
        stem_height = 0.9 * 1000        # 900 mm (height, Z)
    
        crossbar_length = 0.24 * 1000   # 240 mm (horizontal, Y)
        crossbar_width = stem_width     # 13.5 mm (same as stem)
        crossbar_thickness = stem_length # 36 mm (same as stem thickness)
        crossbar_height = crossbar_thickness
    
        # The crossbar is centered horizontally on the stem, and its center is 0.15m (150mm) below the top
        crossbar_z = (stem_height / 2) - 150  # Z position of crossbar center (relative to part center)
        # The stem is centered at (0,0,0), so its top is at +stem_height/2
    
        # Create the vertical stem (extrude along Z, centered)
        stem = (
            cq.Workplane("XY")
            .rect(stem_length, stem_width)
            .extrude(stem_height)
            .translate((0, 0, stem_height / 2))  # Center the stem at (0,0,0)
        )
    
        # Create the crossbar (extrude along X, so it's horizontal in Y)
        # Place its center at (0, 0, crossbar_z)
        crossbar = (
            cq.Workplane("YZ")
            .center(0, crossbar_z)
            .rect(crossbar_length, crossbar_width)
            .extrude(crossbar_thickness)
            .translate((stem_length / 2, 0, 0))  # move so it starts at the front face of the stem
        )
    
        # Combine both parts
        result = stem.union(crossbar)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998300/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998300/gpt_generated.step')
