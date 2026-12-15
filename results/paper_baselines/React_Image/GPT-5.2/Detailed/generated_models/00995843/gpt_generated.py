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
        # Given dimensions (units interpreted as mm in CadQuery by default)
        d1 = 0.567213
        h1 = 0.5625
    
        d2 = 0.266022
        h2 = 0.1875
    
        result = (
            cq.Workplane("XY")
            .circle(d1 / 2.0)
            .extrude(h1)
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(d2 / 2.0)
            .extrude(h2)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00995843/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00995843/gpt_generated.step')
