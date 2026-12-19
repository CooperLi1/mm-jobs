python3 -c "import cadquery as cq, vtk; b=cq.Workplane().box(1,2,3).val(); print(\"vol\", b.Volume(), vtk.vtkVersion.GetVTKVersion())" > $OUT/smoke.txt
echo root=$ROOT >> $OUT/smoke.txt
