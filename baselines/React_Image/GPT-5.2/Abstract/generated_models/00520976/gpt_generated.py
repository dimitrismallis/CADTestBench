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
        main_side = 50.0
        height = 20.0
        small_side = main_side / 5.0  # ~1/5 size
    
        # For a centered main square, the top-right corner is at (main_side/2, main_side/2).
        # To make the small square's top-right corner touch that point, its center must be offset
        # by (-small_side/2, -small_side/2) from that corner.
        small_center_x = main_side / 2.0 - small_side / 2.0
        small_center_y = main_side / 2.0 - small_side / 2.0
    
        result = (
            cq.Workplane("XY")
            .rect(main_side, main_side)
            .extrude(height)
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(small_center_x, small_center_y)
            .rect(small_side, small_side)
            .cutBlind(-height)  # cut down through the full height
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520976/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520976/gpt_generated.step')
