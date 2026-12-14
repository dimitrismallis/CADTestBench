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
        # Parameters (units as given)
        base_xy = 0.830095
        base_h = 0.1703531
    
        pocket_xy = 0.676879
        pocket_depth = 0.105467  # cut down from the top, leaving bottom thickness
    
        bottom_boss_d = 0.327945
        bottom_boss_h = 0.105467
    
        corner_boss_d = 0.25606
        corner_boss_h = 0.094448
    
        # For corner bosses: place near corners but still on the top face.
        # Use the same inset from both edges.
        corner_inset = 0.12
        corner_center_spacing = base_xy - 2 * corner_inset  # distance between opposite corner boss centers
    
        # Base block
        part = cq.Workplane("XY").rect(base_xy, base_xy).extrude(base_h)
    
        # Pocket (hollow) cut from the top, do NOT cut through
        part = (
            part
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(pocket_xy, pocket_xy)
            .cutBlind(-pocket_depth)
        )
    
        # Bottom centered boss (cylinder extruded upward from bottom face)
        part = (
            part
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .circle(bottom_boss_d / 2.0)
            .extrude(bottom_boss_h)
        )
    
        # Four top corner bosses (cylinders extruded upward from top face)
        part = (
            part
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(corner_center_spacing, corner_center_spacing, forConstruction=True)
            .vertices()
            .circle(corner_boss_d / 2.0)
            .extrude(corner_boss_h)
        )
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00852000/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00852000/gpt_generated.step')
