import bpy,sys,json,uuid,secrets,time,math,http.client,concurrent.futures
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from blender_chatgpt_bridge.bridge_server import BridgeController
if not bpy.app.background: raise RuntimeError("Use a fresh background process")
bpy.ops.wm.read_factory_settings(use_empty=True)
token=secrets.token_hex(32)
bridge=BridgeController(0,token,None,10,30)
bridge.start()
pool=concurrent.futures.ThreadPoolExecutor(1)
def send(args):
    c=http.client.HTTPConnection('127.0.0.1',bridge.server.server_port,timeout=12)
    c.request('POST','/v1/commands',json.dumps(dict(request_id=str(uuid.uuid4()),operation='create_primitive',args=args)),{'Authorization':'Bearer '+token,'Content-Type':'application/json'})
    r=c.getresponse()
    data=json.loads(r.read())
    c.close()
    if r.status!=200 or not data['ok']: raise RuntimeError(data)
colors={'Body':(.025,.15,.22),'Steel':(.38,.45,.52),'Copper':(.95,.29,.04),'Dark':(.025,.04,.06)}
for name,rgb in colors.items():
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    m.metallic=.55
    m.roughness=.32
def part(name,color,x,r,d,y=0,z=0,n=64,box=None):
    args=dict(name=name,location=[x,y,z])
    if box: args.update(primitive_type='cube',scale=box)
    else: args.update(primitive_type='cylinder',rotation_euler=[0,math.pi/2,0],radius=r,depth=d,vertices=n)
    f=pool.submit(send,args)
    while not f.done():
        bridge.execute_pending()
        time.sleep(.002)
    f.result()
    o=bpy.data.objects[name]
    o.data.materials.append(bpy.data.materials[color])
    b=o.modifiers.new('Edge finish','BEVEL')
    b.width=.018 if not box else .08
    b.segments=3
    print('HTTP 200',name)
try:
    part('Housing','Body',0,1,3)
    for i in range(14): part('Fin%02d'%i,'Body',-1.3+i*.2,1.14,.085)
    for s in [-1,1]:
        part('Collar'+str(s),'Copper',s*1.49,1.06,.1)
        part('Endbell'+str(s),'Dark',s*1.66,1.045,.24)
        part('Foot'+str(s),'Body',s*.98,0,0,z=-1.09,box=[.26,1.04,.14])
    part('Face','Steel',1.8,.9,.09)
    part('Hub','Dark',1.91,.48,.2)
    part('Bearing','Copper',2.02,.36,.06)
    part('Shaft','Steel',2.49,.23,.94)
    for i in range(8):
        a=i*math.pi/4
        part('Bolt%d'%i,'Dark',1.88,.082,.09,.75*math.cos(a),.75*math.sin(a),6)
    assert len(bpy.data.objects)==33
finally:
    pool.shutdown()
    bridge.stop()
from mathutils import Vector
def aim(o): o.rotation_euler=(Vector((.35,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(7,-9,5))
sc=bpy.context.scene
sc.camera=bpy.context.object
aim(sc.camera)
sc.camera.data.type='ORTHO'
sc.camera.data.ortho_scale=6.8
for pos,p in [((3,-4,6),850),((-3,2,4),1100),((5,3,1),450)]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    l=bpy.context.object
    l.data.energy=p
    l.data.size=5
    aim(l)
sc.world=bpy.data.worlds.new('Studio')
sc.world.color=(.075,.098,.14)
sc.render.engine='CYCLES'
sc.cycles.samples=48
sc.cycles.use_denoising=False
sc.render.resolution_x=960
sc.render.resolution_y=600
sc.render.resolution_percentage=100
sc.render.filepath='//motor.png'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'motor.blend'))
bpy.ops.render.render(write_still=True)
