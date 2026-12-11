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
        bulb_diameter = 0.15
        bulb_radius = bulb_diameter / 2
        bulb_height = 0.0375
    
        stem_length = 0.691425
        stem_width = 0.093715
        stem_height = 0.02625  # slightly less than bulb height
    
        # Create the bulb (cylinder)
        bulb = (
            cq.Workplane("XY")
            .circle(bulb_radius)
            .extrude(bulb_height)
        )
    
        # Position the stem so its bottom is flush with the top of the bulb,
        # and its left edge is tangent to the bulb's top edge.
        # The stem will extend in +Y direction from the bulb.
    
        # The stem's origin is at its center, so we need to calculate the correct position:
        # - Y: bulb_radius + (stem_length / 2) (so left edge is tangent to bulb)
        # - Z: bulb_height (so bottom is flush with bulb top)
        # - X: 0 (centered)
    
        stem = (
            cq.Workplane("XY")
            .transformed(offset=(0, bulb_radius + stem_length / 2, bulb_height))
            .box(stem_width, stem_length, stem_height, centered=(True, True, False))
        )
    
        # Combine bulb and stem
        thermometer = bulb.union(stem)
    
        # Rotate so the stem points up along +Z (thermometer vertical)
        # Currently, stem extends in +Y; rotate -90° about X to bring stem to +Z
        thermometer = thermometer.rotate((0,0,0), (1,0,0), -90)
    
        return thermometer
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520699/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520699/gpt_generated.step')
