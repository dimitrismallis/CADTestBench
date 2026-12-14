import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        plate_height = 30
        plate_width = plate_height * 2/3  # 2/3 ratio
        plate_thickness = 5
        slot_width = 5
        slot_height = plate_height * 0.8  # 80% of plate height
        fillet_radius = 1.0
    
        # Create base plate
        plate = (
            cq.Workplane("XY")
            .rect(plate_width, plate_height)
            .extrude(plate_thickness)
        )
    
        # Create and cut the slot with fillets
        result = (
            plate.faces(">Y")  # Select front face
            .workplane()
            .center(0, 0)  # Center on face
            .rect(slot_width, slot_height)
            .cutThruAll()  # Cut through entire plate
            .edges("|Z")  # Select vertical edges of slot
            .fillet(fillet_radius)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00996962/gpt_generated.stl')
