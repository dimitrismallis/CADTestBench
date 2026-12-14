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
        # Create L-shape with curved vertical section and filleted corner
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)        # Start at origin
            .hLine(15)           # Horizontal part (15mm)
            .spline([            # Curved vertical part
                (15, 5),         # First control point
                (5, 30),         # Second control point
                (15, 60)         # End point (60mm tall)
            ])
            .vLineTo(0)          # Vertical line back down to Y=0
            .close()             # Close the shape
            .extrude(10)         # Extrude 10mm
            # Select only the two straight edges at the inside corner
            .edges("(>X and <Y) or (<Y and >X)")
            .fillet(1.5)         # Add smaller fillet to ensure success
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00995733/gpt_generated.stl')
