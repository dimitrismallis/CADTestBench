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
        flat_to_flat = 30.0   # mm (distance across flats)
        height = 10.0         # mm extrusion height
    
        # For a regular hexagon: across_flats = sqrt(3) * circumradius
        circumradius = flat_to_flat / math.sqrt(3)
        across_corners_diameter = 2.0 * circumradius
    
        hex_prism = (
            cq.Workplane("XY")
            .polygon(6, across_corners_diameter)  # polygon uses diameter (across corners)
            .extrude(height)
        )
        return hex_prism
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00009823/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00009823/gpt_generated.step')
