# decode a draco compressed glb (one mesh) with DracoPy; save npz like head_glb2npz.py
import sys, json, struct, io, numpy as np
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/work_head/pylib')
import DracoPy
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); off=20+n; bl=struct.unpack('<I',b[off:off+4])[0]; bin_=b[off+8:off+8+bl]
def view(i): v=j['bufferViews'][i]; o=v.get('byteOffset',0); return bin_[o:o+v['byteLength']]
pr=j['meshes'][0]['primitives'][0]; ex=pr['extensions']['KHR_draco_mesh_compression']; print(ex, j.get('nodes'))
m=DracoPy.decode(view(ex['bufferView']))
v=np.asarray(m.points,np.float32).reshape(-1,3); f=np.asarray(m.faces,np.int32).reshape(-1,3)
uv=getattr(m,'tex_coord',None); uv=np.asarray(uv,np.float32).reshape(-1,2) if uv is not None else np.zeros((len(v),2),np.float32)
uv=uv.copy(); uv[:,1]=1-uv[:,1]
mat=j['materials'][pr['material']]; t=mat['pbrMetallicRoughness']['baseColorTexture']['index']; im=j['images'][j['textures'][t]['source']]
tex=np.asarray(Image.open(io.BytesIO(view(im['bufferView']))).convert('RGB'))[::-1]
# glTF is y up: convert to Blender's z up
v=np.c_[v[:,0],-v[:,2],v[:,1]]
print(v.shape,f.shape,'bbox',v.min(0),v.max(0),tex.shape)
np.savez(sys.argv[2],v=v,f=f,uv=uv[f],tex=tex)
