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
        # Parameters (mm)
        plate_len = 80.0
        plate_w   = 25.0
        thickness = 4.0
    
        cyl_r = 4.0
        cyl_spacing = 2.0  # edge-to-edge spacing between cylinders
        end_margin = 10.0  # distance from rectangle end to cylinder centers
    
        # Base plate: long rectangle extruded up
        plate = (
            cq.Workplane("XY")
            .rect(plate_len, plate_w)
            .extrude(thickness)
        )
    
        # Two cylinders on one end of the rectangle (on top face), extruded same amount
        center_x = plate_len / 2 - end_margin
        center_y_offset = (2 * cyl_r + cyl_spacing) / 2.0
    
        result = (
            plate
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([
                (center_x, -center_y_offset),
                (center_x,  center_y_offset),
            ])
            .circle(cyl_r)
            .extrude(thickness)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00986814/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00986814/gpt_generated.step')
