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
        # --- Given dimensions (units as provided) ---
        h1 = 0.242143
        h2 = 0.321568
        total_h = 0.56371  # h1 + h2
    
        d_small = 0.332143
        d_large = 0.728571
    
        # Outer diameter: ensure it's larger than the large bore with some wall thickness
        wall = 0.08
        outer_d = d_large + 2 * wall
    
        # Build as two extrusions to mirror the prompt's "first half then second half"
        base = (
            cq.Workplane("XY")
            .circle(outer_d / 2).extrude(h1)
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(outer_d / 2).extrude(h2)
        )
    
        # Cut small bore through first segment only (from bottom, depth h1)
        base = (
            base
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .circle(d_small / 2).cutBlind(h1)
        )
    
        # Cut large bore through second segment only (from top, depth h2)
        base = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(d_large / 2).cutBlind(h2)
        )
    
        # Center on Z for nicer viewing/origin (optional but helpful)
        result = base.translate((0, 0, -total_h / 2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00039681/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00039681/gpt_generated.step')
