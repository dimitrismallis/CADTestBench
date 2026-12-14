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
        # --- Parameters (mm) ---
        head_flat_to_flat = 12.0   # hex head size across flats
        head_height = 5.0          # head thickness
        shaft_diameter = 6.0       # bolt/screw shaft diameter
        shaft_length = 20.0        # shaft extension beyond head
    
        # For cq.Workplane.polygon(nSides, diameter), "diameter" is across vertices.
        # Convert flat-to-flat to across-corners for a regular hex:
        # across_flats = sqrt(3) * R  where R is circumradius (center to vertex)
        # across_corners = 2R = 2*across_flats/sqrt(3)
        hex_across_corners = 2.0 * head_flat_to_flat / math.sqrt(3.0)
    
        # --- Model ---
        head = (
            cq.Workplane("XY")
            .polygon(6, hex_across_corners)
            .extrude(head_height)
        )
    
        screw = (
            head
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(shaft_diameter / 2.0)
            .extrude(shaft_length)  # outward (+Z) from the top of the head
        )
    
        return screw
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00689964/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00689964/gpt_generated.step')
