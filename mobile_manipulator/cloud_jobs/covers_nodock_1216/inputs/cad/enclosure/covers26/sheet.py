"""contact sheets of renders/part_*: sheet.py MODULE"""
import sys, importlib, vtk
m=importlib.import_module(sys.argv[1]); F=[f'renders/part_{k}_{s}.png' for k in m.parts() for s in 'ab']; nc=4; v=vtk.vtkImageAppend(); v.SetAppendAxis(1); R=[]
for i in range(0,len(F),nc):
    h=vtk.vtkImageAppend()
    for f in F[i:i+nc]: r=vtk.vtkPNGReader(); r.SetFileName(f); r.Update(); h.AddInputData(r.GetOutput())
    h.Update(); R.append(h.GetOutput())
for r in R[::-1]: v.AddInputData(r)
w=vtk.vtkPNGWriter(); w.SetFileName(f'renders/sheet_{sys.argv[1]}.png'); w.SetInputConnection(v.GetOutputPort()); w.Write()
