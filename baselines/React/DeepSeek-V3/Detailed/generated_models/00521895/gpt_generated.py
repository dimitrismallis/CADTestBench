import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        box_length = 1.0
        box_width = 0.75
        box_height = 0.75
        cylinder_od = 0.5
        wall_thickness = 0.05
    
        # Create rectangular prism
        box = cq.Workplane("XY").box(box_length, box_width, box_height)
    
        # Create hollow cylinder in center
        result = (
            box.faces(">Z").workplane()
            .circle(cylinder_od/2)  # Outer diameter
            .extrude(-box_height)  # Through entire height
            .faces(">Z[-1]").workplane()  # Select bottom face of cylinder
            .circle((cylinder_od/2) - wall_thickness)  # Inner diameter
            .cutThruAll()  # Create hollow center
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00521895/gpt_generated.stl')
