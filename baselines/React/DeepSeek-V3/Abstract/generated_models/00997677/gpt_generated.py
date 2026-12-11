import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Main table dimensions
        table_length = 120
        table_width = 80
        table_thickness = 8
    
        # Support dimensions
        support_length = 15
        support_width = 20
        support_height = 60
    
        # Create the table top with filleted edges
        table = (
            cq.Workplane("XY")
            .rect(table_length, table_width)
            .extrude(table_thickness)
            .edges("|Z").fillet(2)  # Fillet the vertical edges
        )
    
        # Create both supports at once using pushPoints
        table = (
            table.faces("<Z")  # Select bottom face
            .workplane()
            .pushPoints([
                (-table_length/2 + support_length/2, 0),
                (table_length/2 - support_length/2, 0)
            ])
            .rect(support_length, support_width)
            .extrude(-support_height, combine=True)  # Extrude downward
        )
    
        return table
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997677/gpt_generated.stl')
