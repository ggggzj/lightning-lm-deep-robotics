import numpy as np,re,sys
from pathlib import Path
from trajectory import *
from scipy.spatial.transform import Rotation
def data(d,kind=1):
 t,scans=read(d+'.bin')
 f=next(Path(d+'/log').glob('*/details*'))
 lines=re.findall('create kf .*?time: ([0-9.]+)',f.read_text(errors='ignore'))
 times=np.array(list(map(float,lines)))-1722373472
 assert len(times)==len(scans),(len(times),len(scans))
 poses=np.linalg.inv(t[kind,0])@t[kind]
 return poses,scans,times
if __name__=='__main__':
 for d in sys.argv[1:]:
  t,scans,times=data(d)
  print(d)
  print('kf,time,x,y,z,roll,pitch,yaw')
  print(np.round(np.column_stack([np.arange(len(t)),times,t[:,:3,3],Rotation.from_matrix(t[:,:3,:3]).as_euler('xyz',degrees=True)])[::30],1))
