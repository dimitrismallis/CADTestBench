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
        main_w = 40
        main_h = 20
        thickness = 3
        cutout_w = 8
        cutout_h = 6
    
        # Create the main rectangle and extrude
        result = (
            cq.Workplane("XY")
            .rect(main_w, main_h)
            .extrude(thickness)
        )
    
        # Cutout: bottom left
        result = (
            result.faces(">Z")
            .workplane(origin=( -main_w/2 + cutout_w/2, -main_h/2 + cutout_h/2 ))
            .rect(cutout_w, cutout_h)
            .cutBlind(-thickness)
        )
    
        # Cutout: bottom right
        result = (
            result.faces(">Z")
            .workplane(origin=( main_w/2 - cutout_w/2, -main_h/2 + cutout_h/2 ))
            .rect(cutout_w, cutout_h)
            .cutBlind(-thickness)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00984234/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00984234/gpt_generated.step')
